## TestScript Name
RDKV_CERT_FIREBOLT_API_Actions

## Table of Contents

1. [Objective](#objective)
2. [Plugin Pre-conditions](#plugin-pre-conditions)
3. [Test Cases](#test-cases)
   - [Actions_start](#actions_start)
   - [Actions_intent](#actions_intent)
4. [Plugin Post-conditions](#plugin-post-conditions)
5. [Test Attributes](#test-attributes)

## Objective

To validate the Firebolt **Actions** API module on the device through the Firebolt certification application.

## Plugin Pre-conditions

### Plugin Pre-condition 1: Configure_Test_Environment

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Configure the package file locator | Set `PACKAGEMANAGER_FILE_LOCATOR` in the device or device-type configuration file to the path on the device where the downloaded packages are stored | The file locator path should be configured correctly in the device-specific configuration file |
| 2 | Host the Firebolt certification bolt package | Host the bolt package `<firebolt_cert_bundle>` at `<app_download_url>` so that it can be downloaded from `<app_download_url>/<firebolt_cert_bundle>`. The values `app_download_url`, `firebolt_cert_bundle` and `firebolt_cert_app_id` are configured in `AppManagerConfig.py`. The package ID must be `<firebolt_cert_app_id>` and the entry point URL of the package must be<br>`<TM_URL>/firebolt/?broker_url=<TM_URL with ws or wss scheme>/firebolt-broker&appId=<firebolt_cert_app_id>&x=0.1` | The bolt package should be downloadable by the device and should load the Firebolt certification web app served by the Test Manager |
| 3 | Create the Firebolt device configuration file | Create `<device name>.yaml` (or `<device type>.yaml`) in `fileStore/tdkvFireboltConfig`. In its `configuration` section set `mode` to `SDK` or `Transport` and set `firebolt_probe_method` to the Firebolt API used to check that the application is ready (for example `device.uid`). Optionally set `firebolt_test_filter` to a comma separated list of case IDs, names or tags (not case sensitive) to run only the matching cases of this script; leave it empty to run all the cases | The configuration file should exist for the device and its `configuration` section should contain valid values |

### Plugin Pre-condition 2: Activate_Required_Plugins

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Check DownloadManager plugin status | Check active status of DownloadManager plugin<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.status@org.rdk.DownloadManager"}' http://127.0.0.1:9998/jsonrpc` | The plugin state should be returned successfully |
| 2 | Check AppPackageManager plugin status | Check active status of AppPackageManager plugin<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.status@org.rdk.AppPackageManager"}' http://127.0.0.1:9998/jsonrpc` | The plugin state should be returned successfully |
| 3 | Check AppManager plugin status | Check active status of AppManager plugin<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.status@org.rdk.AppManager"}' http://127.0.0.1:9998/jsonrpc` | The plugin state should be returned successfully |
| 4 | Activate plugins | *(Conditional statement executed only if any of the three plugins is not in the activated state)*<br>Activate DownloadManager, AppPackageManager and AppManager plugins and wait for 10 seconds<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.activate", "params": {"callsign": "org.rdk.DownloadManager"}}' http://127.0.0.1:9998/jsonrpc`<br><br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.activate", "params": {"callsign": "org.rdk.AppPackageManager"}}' http://127.0.0.1:9998/jsonrpc`<br><br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.activate", "params": {"callsign": "org.rdk.AppManager"}}' http://127.0.0.1:9998/jsonrpc` | All three plugins should be activated successfully |

### Plugin Pre-condition 3: Install_Firebolt_Certification_App

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Check if the application is installed | Get the installed packages and check whether the Firebolt certification application is already installed<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.1.listPackages"}' http://127.0.0.1:9998/jsonrpc` | The installed packages list should be returned successfully. If the application is already installed, steps 2 to 4 are skipped |
| 2 | Download the bolt package | *(Conditional statement executed only if the application is not installed)*<br>Download the bolt package through DownloadManager and wait for 10 seconds<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.DownloadManager.1.download", "params": {"url": "<app_download_url>/<firebolt_cert_bundle>"}}' http://127.0.0.1:9998/jsonrpc` | The bolt package should be downloaded successfully and the download details should be returned |
| 3 | Install the application | *(Conditional statement executed only if the application is not installed)*<br>Install the package using the file locator built from `PACKAGEMANAGER_FILE_LOCATOR` and the download details<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.install", "params": {"packageId": "<firebolt_cert_app_id>", "version": "0.1.0", "additionalMetadata": [{"name": "type", "value": "native/dac-app"}], "fileLocator": "<PACKAGEMANAGER_FILE_LOCATOR><download details>"}}' http://127.0.0.1:9998/jsonrpc` | The application should be installed successfully |
| 4 | Verify the installation | *(Conditional statement executed only if the application is installed in step 3)*<br>Get the installed packages and check that the Firebolt certification application is listed. The application is not launched at this stage<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.1.listPackages"}' http://127.0.0.1:9998/jsonrpc` | The Firebolt certification application should be listed in the installed packages |

### Plugin Pre-condition 4: Launch_Firebolt_Certification_App

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Check the installed application | Get the installed packages and check that the Firebolt certification application is installed<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.1.listPackages"}' http://127.0.0.1:9998/jsonrpc` | The application should be listed in the installed packages, otherwise the execution is stopped with an error |
| 2 | Get the device MAC address | Get the network addresses of the device and use the MAC address of the `eth0` interface to derive the ID of the broker topic<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "DeviceInfo.1.addresses", "params": {}}' http://127.0.0.1:9998/jsonrpc` | The response should contain an `eth0` entry with a valid MAC address that is not all zeros or all `F` |
| 3 | Start the broker and web server | Build the Firebolt certification web app if it is not built yet, then start the message broker and the web server of the app, or reuse the ones that are already running | The message broker and the web server should be running and reachable |
| 4 | Launch the application | Launch the Firebolt certification application<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppManager.launchApp", "params": {"appId": "<firebolt_cert_app_id>", "intent": "", "launchArgs": ""}}' http://127.0.0.1:9998/jsonrpc` | The launch request should be accepted successfully |
| 5 | Check the application health | Send a health check request to the application through the broker and retry every 0.5 seconds for up to 60 seconds<br>`{"task": "healthCheck", "params": {}}` | The response should contain `status` as `OK`, `state` as `READY` and `appId` as `<firebolt_cert_app_id>` |
| 6 | Call the probe API | Call the Firebolt API configured as `firebolt_probe_method` (for example `device.uid`) through the application<br>`{"task": "callMethod", "params": {"method": "<firebolt_probe_method>", "methodParams": {}}}` | The API should return a result without an error and the application should be ready to run the test cases |

## Test Cases

<a id="actions_start"></a>
### TestCase Name
Actions_start

### TestCase ID
FIREBOLT_API_ACTIONS_01

### TestCase Objective
Verify that a search intent is accepted by the platform and that the start result is null. Suite case ID: `API_actions_start`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Send a search intent | Call the Firebolt API Actions.start with a search intent through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "actions.start", "methodParams": {"intent": {"action": "search", "data": {"query": "firebolt-cert-unit-test"}, "context": {"source": "voice"}}}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="actions_intent"></a>
### TestCase Name
Actions_intent

### TestCase ID
FIREBOLT_API_ACTIONS_02

### TestCase Objective
Verify that intentId is a nonnegative integer and intent is a JSON object. This single read does not verify that the intent ID increases. Suite case ID: `API_actions_intent`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the intent API | Call the Firebolt API Actions.intent through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "actions.intent", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the intent ID type | Check the type of the value at `/result/intentId` | The intent ID should be an integer value |
| 3 | Validate the intent ID range | Check that the value at `/result/intentId` is greater than or equal to 0 | The intent ID should be greater than or equal to 0 |
| 4 | Validate the intent | Check the type of the value at `/result/intent` | The intent should be a JSON object |

## Plugin Post-conditions

### Plugin Post-condition 1: Release_Firebolt_Services

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Release the broker and web server | Release the message broker and the web server, which stop when no other run is using them | The broker and the web server should be released successfully |

### Plugin Post-condition 2: Collect_Firebolt_Reports

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Save the Firebolt reports | Move the JSON report, the HTML report and the log of the run to the execution logs with the file name prefix `<log path><execution id>_<device id>_<result id>_` | The reports should be available in the execution logs |

### Plugin Post-condition 3: Terminate_Firebolt_Certification_App

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Terminate the application | Wait for 10 seconds and terminate the Firebolt certification application<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppManager.1.terminateApp", "params": {"appId": "<firebolt_cert_app_id>"}}' http://127.0.0.1:9998/jsonrpc` | The application should be terminated successfully |

## Test Attributes

**Supported Models** : RPI, IPSTB

**Estimated duration** : 2 mins

**Priority** : High

**Release Version** : M156

<div align="right"><a href="#testscript-name">Go to Top</a></div>
