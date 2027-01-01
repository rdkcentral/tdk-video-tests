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

# use tdklib library,which provides a wrapper for tdk testcase script
import time
import tdklib
import StabilityTestUtility
import rdkv_fireboltlib
import AppManagerConfig

#Test component to be tested
obj = tdklib.TDKScriptingLibrary("rdkv_firebolt","1",standAlone=True);

#IP and Port of device type, No need to change,
#This will be replaced with corresponding DUT Ip and port while executing script
ip = <ipaddress>
port = <port>
obj.configureTestCase(ip,port,'RDKV_CERT_FIREBOLT_API_SpeechSynthesis');

#Get the result of connection with test component and DUT
result =obj.getLoadModuleResult();
print("[LIB LOAD STATUS]  :  %s" %result);
obj.setLoadModuleStatus(result)

expectedResult = "SUCCESS"
suite_name = 'firebolt_api_validation.json'
module_name = 'speechsynthesis'
if expectedResult in result.upper():
    rdkv_fireboltlib.print_module_header(suite_name, module_name)
    status ="SUCCESS"
    print("\nCheck the status of AppManagers in the device")
    plugins_list = ["org.rdk.DownloadManager", "org.rdk.AppPackageManager", "org.rdk.AppManager"]
    plugin_status_needed = {"org.rdk.DownloadManager":"activated", "org.rdk.AppPackageManager":"activated","org.rdk.AppManager":"activated"}
    curr_plugins_status_dict = StabilityTestUtility.get_plugins_status(obj,plugins_list)
    if curr_plugins_status_dict != plugin_status_needed:
        status = StabilityTestUtility.set_plugins_status(obj,plugin_status_needed)
        time.sleep(10)
    app_name = AppManagerConfig.firebolt_cert_app_id
    if status == "SUCCESS":
        status = rdkv_fireboltlib.firebolt_install_app(obj)
    if status == "SUCCESS":
        tdkTestObj = obj.createTestStep('firebolt_run_suite')
        tdkTestObj.addParameter("suitename", suite_name)
        tdkTestObj.addParameter("module", module_name)
        tdkTestObj.executeTestCase(expectedResult)
        result = tdkTestObj.getResult()
        tdkTestObj.setResultStatus("SUCCESS" if result == "SUCCESS" else "FAILURE")
        time.sleep(10)
        rdkv_fireboltlib.print_post_requisite_header(obj)
        tdkTestObj = obj.createTestStep('rdkv_terminate_app')
        tdkTestObj.addParameter("app_id",app_name)
        tdkTestObj.executeTestCase(expectedResult)
        result = tdkTestObj.getResult()
        if result == "SUCCESS":
            tdkTestObj.setResultStatus("SUCCESS")
        else:
            tdkTestObj.setResultStatus("FAILURE")
            print("Unable to terminate the app")
        rdkv_fireboltlib.print_post_requisite_status(obj, "SUCCESS" if result == "SUCCESS" else "FAILURE")
    else:
        obj.setLoadModuleStatus("FAILURE")
        print("Failed to prepare the Firebolt app or activate the required AppManager plugins")
        rdkv_fireboltlib.print_prerequisite_status("FAILURE")
    rdkv_fireboltlib.print_module_summary()
    obj.unloadModule("rdkv_firebolt")
else:
    obj.setLoadModuleStatus("FAILURE");
    print("Failed to load module")