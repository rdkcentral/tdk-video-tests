##########################################################################
# If not stated otherwise in this file or this component's Licenses.txt
# file the following copyright and licenses apply:
#
# Copyright 2026 RDK Management
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
##########################################################################

import json
from pathlib import Path
import shutil
import sys

import requests
import AppManagerConfig

FIREBOLT_SOURCE = Path(__file__).resolve().parent / "firebolt" / "src"
if str(FIREBOLT_SOURCE) not in sys.path:
    sys.path.insert(0, str(FIREBOLT_SOURCE))

from firebolt_cert.reporting import atomic_json, format_error, write_html
from firebolt_cert.definitions import load_suite
from firebolt_cert.runner import run
from firebolt_cert.validation import normalize_mapping_entries, object_schema, read_yaml, validate

deviceIP=""
devicePort=""
deviceName=""
deviceType=""
realpath=""
securityEnabled=False
deviceToken=""
logged_config_files = set()
# Shared with the TDK script: tdkStandAlonelib imports this library with importlib, so the script's
# "import rdkv_fireboltlib" and the step dispatcher use the same module instance.
module_state = {}

def get_step_description(method, params):
    return "Install, run and collect Firebolt certification reports"

#---------------------------------------------------------------
#INITIALIZE THE MODULE
#---------------------------------------------------------------
def init_module(libobj,port,deviceInfo):
    global deviceIP
    global devicePort
    global deviceName
    global deviceType
    global libObj
    global realpath
    global deviceMac
    deviceIP = libobj.ip;
    devicePort = port
    deviceName = deviceInfo["devicename"]
    deviceType = deviceInfo["boxtype"]
    libObj = libobj
    realpath = libobj.realpath
    try:
        deviceMac = deviceInfo["mac"]
    except Exception as e:
        print("\nException Occurred while getting MAC \n")
        print(e)

def get_tm_base_url():
    tm_base_url = libObj.url.rstrip("/")
    if tm_base_url.endswith("/tdkservice"):
        tm_base_url = tm_base_url[:-len("/tdkservice")]
    return tm_base_url


def firebolt_execute():
    reporting_id = "tdk_%s" % (libObj.execID)
    report_server_url = get_tm_base_url() + "/firebolt-reports/"
    response = requests.post(report_server_url + "automation/runs", json={
            "deviceIp": libObj.ip, "reportingId": reporting_id,
            "timeout": 4500
        }, timeout=20)
    response.raise_for_status()
    print("[INFO] Execution reportingId: " + reporting_id)

def log_device_config_file(config_file):
    if config_file not in logged_config_files:
        print("[INFO]: Using Device config file: %s" % config_file)
        logged_config_files.add(config_file)


def getConfigFileName(basePath):
    config_path = Path(basePath) / "fileStore" / "tdkvFireboltConfig"
    for name in (deviceName, deviceType):
        config_file = config_path / (name + ".yaml")
        if config_file.is_file():
            log_device_config_file(str(config_file))
            return str(config_file), "SUCCESS"
    print("[ERROR]: No Device config file found: %s or %s" % (
        config_path / (deviceName + ".yaml"),
        config_path / (deviceType + ".yaml")))
    return "", "FAILURE"


def move_firebolt_reports(report):
    """Move this run's evidence to TDK's execution-specific filename prefix."""
    download_path = '{}{}_{}_{}'.format(
        libObj.logpath, str(libObj.execID), str(libObj.execDevId), str(libObj.resultId))
    paths = {
        key: (Path(report[key]), Path(download_path + "_" + Path(report[key]).name))
        for key in ("report_path", "html_path", "log_path") if report.get(key)
    }
    for source, destination in paths.values():
        if not source.is_file():
            raise FileNotFoundError("Firebolt report file not found: %s" % source)
        if destination.exists():
            raise FileExistsError("Firebolt report destination already exists: %s" % destination)
    latest_path = paths["report_path"][0].parent / "latest.json"
    for key, (source, destination) in paths.items():
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(destination))
        report[key] = str(destination)

    atomic_json(Path(report["report_path"]), report)
    if report.get("html_path"):
        write_html(report, Path(report["html_path"]))
    if latest_path.is_file():
        latest = json.loads(latest_path.read_text(encoding="utf-8"))
        if latest.get("report_path") == str(paths["report_path"][0]):
            latest.update({key: report[key] for key in paths})
            atomic_json(latest_path, latest)


def select_module_cases(suite_path, module, tokens):
    """Return the IDs of the module's cases, narrowed by filter tokens; raise if none are selected."""
    prefix = "API_%s_" % module
    cases = [test for test in load_suite(suite_path)["tests"] if test["id"].startswith(prefix)]
    if not cases:
        raise ValueError("No %s cases found in %s" % (module, suite_path))
    if tokens:
        # Tokens naming other modules match nothing here, so they are ignored.
        cases = [test for test in cases if any(token.lower() in " ".join(
            [test["id"], test.get("name", ""), *test.get("tags", [])]).lower() for token in tokens)]
        if not cases:
            raise ValueError("firebolt_test_filter matched no %s cases" % module)
    return [test["id"] for test in cases]


def firebolt_install_app(obj):
    """Prepare the TDK certification app without launching it; standalone provisioning uses SCP."""
    import rdkv_performancelib

    app_download_url = AppManagerConfig.app_download_url
    if "TM_URL" in app_download_url:
        tm_url = obj.url.rstrip("/")
        if tm_url.endswith("/tdkservice"):
            tm_url = tm_url[:-len("/tdkservice")]
        app_download_url = app_download_url.replace("TM_URL", tm_url)
    status = rdkv_performancelib.rdkservice_install_launch_app(
        obj, AppManagerConfig.firebolt_cert_bundle, AppManagerConfig.firebolt_cert_app_id,
        app_download_url.rstrip("/"), launch=False)
    if status != "SUCCESS":
        print("[ERROR]: Failed to prepare Firebolt certification app %s" % AppManagerConfig.firebolt_cert_app_id)
    return status


def firebolt_run_suite(suitename, module=""):
    """Run a TDK suite after the script prepares the app, then move reports to the TDK log prefix."""
    report = None
    try:
        config_file, status = getConfigFileName(libObj.realpath)
        if status != "SUCCESS":
            print_prerequisite_status("FAILURE")
            return "EXCEPTION OCCURRED"

        config = {
            "firebolt_cert_app_id": AppManagerConfig.firebolt_cert_app_id,
        }
        config["firebolt_tm_url"] = get_tm_base_url()
        settings = normalize_mapping_entries(read_yaml(Path(config_file)).get("configuration"),
                                             f"{config_file}: configuration")
        validate(settings, object_schema({
            "mode": {"enum": ["SDK", "Transport"]},
            "firebolt_probe_method": {"type": "string", "minLength": 1, "pattern": "\\S"},
            "firebolt_test_filter": {"type": "string"},
        }, ("mode", "firebolt_probe_method")),
                 f"{config_file}: configuration")
        config["mode"] = settings["mode"]
        config["firebolt_probe_method"] = settings["firebolt_probe_method"]

        file_store = Path(libObj.realpath) / "fileStore"
        config["device_ip"] = libObj.ip
        # TDK passes the device's Thunder port, not its agent port, to init_module.
        config["thunder_port"] = int(devicePort)
        config["device_profile"] = str(Path(config_file).resolve())
        # Stage reports under the framework root before moving them to TDK's execution log location.
        config["firebolt_report_directory"] = str((FIREBOLT_SOURCE.parent / "reports").resolve())
        config["firebolt_web_app_source"] = str((FIREBOLT_SOURCE.parent / "firebolt_webapp").resolve())

        suite_path = Path(suitename)
        if not suite_path.is_absolute():
            suite_path = file_store / "firebolt" / "testSuites" / suite_path
        match = [token.strip() for token in
                 settings.get("firebolt_test_filter", "").split(",") if token.strip()]
        selection = {"match": match}
        if module:
            selection = {"test_ids": select_module_cases(suite_path.resolve(), module, match)}
        report = run(config, suite_path.resolve(), log_stream=sys.stdout, log_style="tdk", **selection)
        module_state["report"] = report
        move_firebolt_reports(report)
        if report.get("error"):
            print("[ERROR]: Firebolt run failed: %s" % format_error(report["error"]))
        for error in report.get("cleanup_errors", []):
            print("[ERROR]: Firebolt cleanup problem: %s" % error["message"])
        # TDK's standalone dispatcher treats other nonempty strings, including FAILURE, as success.
        return "SUCCESS" if report["exit_code"] == 0 and report["status"] == "SUCCESS" else "EXCEPTION OCCURRED"
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
        print("[ERROR]: Firebolt suite %s failed: %s" % (suitename, error))
        if report is None:
            # The framework prints the pre-requisite status only once its run has started.
            print_prerequisite_status("FAILURE")
        return "EXCEPTION OCCURRED"


def _suite_path(suitename):
    path = Path(suitename)
    return path if path.is_absolute() else FIREBOLT_SOURCE.parent / "testSuites" / path


def close_tdk_step(obj):
    """Print TDK's pending "[STEP N END]" line now, so it does not appear inside the next section."""
    tdk_standalone = sys.modules.get("tdkStandAlonelib")
    close_pending_step = getattr(tdk_standalone, "closePendingStep", None)
    if close_pending_step:
        close_pending_step(obj)


def print_module_header(suitename, module):
    """Print the module banner and the Plugin Pre-requisite heading before the script's first step."""
    module_state.clear()
    module_state.update(module=module, total=0, report=None, prerequisite=None, post_requisite=None)
    try:
        module_state["total"] = len(select_module_cases(_suite_path(suitename).resolve(), module, []))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print("[ERROR]: Unable to count %s cases in %s: %s" % (module, suitename, error))
    print("\n" + "#" * 84)
    print("%sMODULE NAME :  %s   " % (" " * 14, module.upper()))
    print("#" * 84)
    print("MODULE TOTAL TEST CASES: %d" % module_state["total"])
    print("\n#---------------------------- Plugin Pre-requisite ----------------------------#")


def print_prerequisite_status(status):
    """Print the pre-requisite status when it fails before the framework run can report it."""
    module_state["prerequisite"] = status
    print("\n#--------- [Pre-requisite Status] : %s ----------#" % status)
    print("\nPlugin Pre-requisite Status: %s" % status)


def print_post_requisite_header(obj):
    """Close the suite step, then print the Plugin Post-requisite heading before the cleanup steps."""
    close_tdk_step(obj)
    print("\n#---------------------------- Plugin Post-requisite ----------------------------#")


def print_post_requisite_status(obj, status):
    """Close the last cleanup step, then print the post-requisite status."""
    close_tdk_step(obj)
    module_state["post_requisite"] = status
    print("\n#--------- [Post-requisite Status] : %s ----------#" % status)
    print("\nPlugin Post-requisite Status: %s" % status)


def print_module_summary():
    """Print passed/failed case lists and the module summary; return the overall execution result."""
    report = module_state.get("report")
    tests = report["tests"] if report else []
    passed = [test["id"] for test in tests if test["status"] == "SUCCESS"]
    failed = [test["id"] for test in tests if test["status"] == "FAILURE"]
    executed = len(passed) + len(failed)
    total = module_state.get("total", 0)
    for title, cases in (("PASSED", passed), ("FAILED", failed)):
        if cases:
            print("\n------------------- %s TEST CASES LIST -------------------" % title)
            for index, case_id in enumerate(cases, 1):
                print("%d. %s" % (index, case_id))
    print("\n======================== MODULE TEST SUMMARY ======================")
    print("MODULE NAME    :  %s" % module_state.get("module", "").upper())
    print("TOTAL TESTS    :  %d" % total)
    print("EXECUTED TESTS :  %d" % executed)
    print("PASSED TESTS   :  %d" % len(passed))
    print("FAILED TESTS   :  %d" % len(failed))
    # Skipped, filtered-out, and not-run (blocked) cases.
    print("N/A TESTS      :  %d" % max(total - executed, 0))
    plugin_status = "SUCCESS" if report and report["exit_code"] == 0 and report["status"] == "SUCCESS" else "FAILURE"
    print("\nFinal Plugin Tests Status: %s" % plugin_status)
    result = "SUCCESS" if (plugin_status == "SUCCESS" and module_state.get("prerequisite") != "FAILURE"
                           and module_state.get("post_requisite") == "SUCCESS") else "FAILURE"
    print("\n[TEST EXECUTION RESULT] : %s" % result)
    return result