## TestScript Name
RDKV_CERT_FIREBOLT_API_Device

## Table of Contents

1. [Objective](#objective)
2. [Plugin Pre-conditions](#plugin-pre-conditions)
3. [Test Cases](#test-cases)
   - [Device_uid](#device_uid)
   - [Device_deviceClass](#device_deviceclass)
   - [Device_uptime_negative](#device_uptime_negative)
   - [Device_timeInActiveState_negative](#device_timeinactivestate_negative)
   - [Device_chipsetId_negative](#device_chipsetid_negative)
   - [Device_hdr](#device_hdr)
   - [Device_dolbyAtmosExperienceAvailable](#device_dolbyatmosexperienceavailable)
   - [Device_osName](#device_osname)
   - [Device_osVersion](#device_osversion)
   - [Device_firmware](#device_firmware)
   - [Device_name](#device_name)
4. [Plugin Post-conditions](#plugin-post-conditions)
5. [Test Attributes](#test-attributes)

## Objective

To validate the Firebolt **Device** API module on the device through the Firebolt certification application.

## Plugin Pre-conditions

### Plugin Pre-condition 1: Configure_Test_Environment

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Configure the package file locator | Set `PACKAGEMANAGER_FILE_LOCATOR` in the device or device-type configuration file to the path on the device where the downloaded packages are stored | The file locator path should be configured correctly in the device-specific configuration file |
| 2 | Host the Firebolt certification bolt package | Host the bolt package `<firebolt_cert_bundle>` at `<app_download_url>` so that it can be downloaded from `<app_download_url>/<firebolt_cert_bundle>`. The values `app_download_url`, `firebolt_cert_bundle` and `firebolt_cert_app_id` are configured in `AppManagerConfig.py`. The package ID must be `<firebolt_cert_app_id>` and the entry point URL of the package must be<br>`<TM_URL>/firebolt/?broker_url=<TM_URL with ws or wss scheme>/firebolt-broker&appId=<firebolt_cert_app_id>&x=0.1` | The bolt package should be downloadable by the device and should load the Firebolt certification web app served by the Test Manager |
| 3 | Create the Firebolt device configuration file | Create `<device name>.yaml` (or `<device type>.yaml`) in `fileStore/tdkvFireboltConfig`. In its `configuration` section set `mode` to `SDK` or `Transport` and set `firebolt_probe_method` to the Firebolt API used to check that the application is ready (for example `device.uid`). Optionally set `firebolt_test_filter` to a comma separated list of case IDs, names or tags (not case sensitive) to run only the matching cases of this script; leave it empty to run all the cases | The configuration file should exist for the device and its `configuration` section should contain valid values |

### Plugin Pre-condition 2: Configure_Device_Parameters

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Configure the expected device values | In the `device` section of the device configuration file set `deviceClass` to `ott`, `stb` or `tv` (lower case, as returned by the Firebolt API) and set `hdr10`, `hdr10Plus`, `dolbyVision`, `hlg` and `dolbyAtmosExperienceAvailable` to `true` or `false` according to the capabilities of the device. The test cases read these values as `Device.<name>`. When a value is missing, the test case that uses it is not executed and fails with a configuration required error | The expected device values should be configured in the `device` section of the device configuration file |
| 2 | Enable SSH access to the device | The device must accept SSH connections as the user `root` on port 22 without an interactive password prompt, from the host that runs the Test Manager. The file `/version.txt` on the device must contain a line with `imagename:<firmware image name>` | The device should be reachable over SSH and the firmware image name should be available in `/version.txt` |

### Plugin Pre-condition 3: Activate_Required_Plugins

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Check DownloadManager plugin status | Check active status of DownloadManager plugin<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.status@org.rdk.DownloadManager"}' http://127.0.0.1:9998/jsonrpc` | The plugin state should be returned successfully |
| 2 | Check AppPackageManager plugin status | Check active status of AppPackageManager plugin<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.status@org.rdk.AppPackageManager"}' http://127.0.0.1:9998/jsonrpc` | The plugin state should be returned successfully |
| 3 | Check AppManager plugin status | Check active status of AppManager plugin<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.status@org.rdk.AppManager"}' http://127.0.0.1:9998/jsonrpc` | The plugin state should be returned successfully |
| 4 | Activate plugins | *(Conditional statement executed only if any of the three plugins is not in the activated state)*<br>Activate DownloadManager, AppPackageManager and AppManager plugins and wait for 10 seconds<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.activate", "params": {"callsign": "org.rdk.DownloadManager"}}' http://127.0.0.1:9998/jsonrpc`<br><br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.activate", "params": {"callsign": "org.rdk.AppPackageManager"}}' http://127.0.0.1:9998/jsonrpc`<br><br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "Controller.1.activate", "params": {"callsign": "org.rdk.AppManager"}}' http://127.0.0.1:9998/jsonrpc` | All three plugins should be activated successfully |

### Plugin Pre-condition 4: Install_Firebolt_Certification_App

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Check if the application is installed | Get the installed packages and check whether the Firebolt certification application is already installed<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.1.listPackages"}' http://127.0.0.1:9998/jsonrpc` | The installed packages list should be returned successfully. If the application is already installed, steps 2 to 4 are skipped |
| 2 | Download the bolt package | *(Conditional statement executed only if the application is not installed)*<br>Download the bolt package through DownloadManager and wait for 10 seconds<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.DownloadManager.1.download", "params": {"url": "<app_download_url>/<firebolt_cert_bundle>"}}' http://127.0.0.1:9998/jsonrpc` | The bolt package should be downloaded successfully and the download details should be returned |
| 3 | Install the application | *(Conditional statement executed only if the application is not installed)*<br>Install the package using the file locator built from `PACKAGEMANAGER_FILE_LOCATOR` and the download details<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.install", "params": {"packageId": "<firebolt_cert_app_id>", "version": "0.1.0", "additionalMetadata": [{"name": "type", "value": "native/dac-app"}], "fileLocator": "<PACKAGEMANAGER_FILE_LOCATOR><download details>"}}' http://127.0.0.1:9998/jsonrpc` | The application should be installed successfully |
| 4 | Verify the installation | *(Conditional statement executed only if the application is installed in step 3)*<br>Get the installed packages and check that the Firebolt certification application is listed. The application is not launched at this stage<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.1.listPackages"}' http://127.0.0.1:9998/jsonrpc` | The Firebolt certification application should be listed in the installed packages |

### Plugin Pre-condition 5: Launch_Firebolt_Certification_App

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Check the installed application | Get the installed packages and check that the Firebolt certification application is installed<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppPackageManager.1.listPackages"}' http://127.0.0.1:9998/jsonrpc` | The application should be listed in the installed packages, otherwise the execution is stopped with an error |
| 2 | Get the device MAC address | Get the network addresses of the device and use the MAC address of the `eth0` interface to derive the ID of the broker topic<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "DeviceInfo.1.addresses", "params": {}}' http://127.0.0.1:9998/jsonrpc` | The response should contain an `eth0` entry with a valid MAC address that is not all zeros or all `F` |
| 3 | Start the broker and web server | Build the Firebolt certification web app if it is not built yet, then start the message broker and the web server of the app, or reuse the ones that are already running | The message broker and the web server should be running and reachable |
| 4 | Launch the application | Launch the Firebolt certification application<br>`curl -d '{"jsonrpc": "2.0", "id": 3, "method": "org.rdk.AppManager.launchApp", "params": {"appId": "<firebolt_cert_app_id>", "intent": "", "launchArgs": ""}}' http://127.0.0.1:9998/jsonrpc` | The launch request should be accepted successfully |
| 5 | Check the application health | Send a health check request to the application through the broker and retry every 0.5 seconds for up to 60 seconds<br>`{"task": "healthCheck", "params": {}}` | The response should contain `status` as `OK`, `state` as `READY` and `appId` as `<firebolt_cert_app_id>` |
| 6 | Call the probe API | Call the Firebolt API configured as `firebolt_probe_method` (for example `device.uid`) through the application<br>`{"task": "callMethod", "params": {"method": "<firebolt_probe_method>", "methodParams": {}}}` | The API should return a result without an error and the application should be ready to run the test cases |

## Test Cases

<a id="device_uid"></a>
### TestCase Name
Device_uid

### TestCase ID
FIREBOLT_API_DEVICE_01

### TestCase Objective
Verify that the device identifier is a UUID string. Suite case ID: `API_device_uid`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the device UID API | Call the Firebolt API Device.uid through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.uid", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the device identifier | Check that the value at `/result` matches the pattern `^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\Z` | The device identifier should be a UUID string |

---

<a id="device_deviceclass"></a>
### TestCase Name
Device_deviceClass

### TestCase ID
FIREBOLT_API_DEVICE_02

### TestCase Objective
Verify that the device class is the configured value, which is ott, stb or tv. Suite case ID: `API_device_deviceClass`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the device class API | Call the Firebolt API Device.deviceClass through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.deviceClass", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the device class | Check that the value at `/result` is equal to the value configured as `deviceClass` in the `device` section of the device configuration file | The device class should be equal to the configured value |

---

<a id="device_uptime_negative"></a>
### TestCase Name
Device_uptime_negative

### TestCase ID
FIREBOLT_API_DEVICE_03

### TestCase Objective
Verify that the Device uptime API is not accessible via Firebolt Web. Suite case ID: `API_device_uptime`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the uptime API | Call the Firebolt API Device.uptime through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.uptime", "methodParams": {}}}` | The application should return a response to the request within the request timeout |
| 2 | Validate the error response | Check that the response contains an error with a string message and no result<br>`{"error": {"code": "SdkMethodNotAvailable", "message": "<error message>"}}` | The API should return the error code `SdkMethodNotAvailable` and no result |

---

<a id="device_timeinactivestate_negative"></a>
### TestCase Name
Device_timeInActiveState_negative

### TestCase ID
FIREBOLT_API_DEVICE_04

### TestCase Objective
Verify that the Device timeInActiveState API is not accessible via Firebolt Web. Suite case ID: `API_device_timeInActiveState`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the time in active state API | Call the Firebolt API Device.timeInActiveState through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.timeInActiveState", "methodParams": {}}}` | The application should return a response to the request within the request timeout |
| 2 | Validate the error response | Check that the response contains an error with a string message and no result<br>`{"error": {"code": "SdkMethodNotAvailable", "message": "<error message>"}}` | The API should return the error code `SdkMethodNotAvailable` and no result |

---

<a id="device_chipsetid_negative"></a>
### TestCase Name
Device_chipsetId_negative

### TestCase ID
FIREBOLT_API_DEVICE_05

### TestCase Objective
Verify that the Device chipsetId API is not accessible via Firebolt Web. Suite case ID: `API_device_chipsetId`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the chipset ID API | Call the Firebolt API Device.chipsetId through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.chipsetId", "methodParams": {}}}` | The application should return a response to the request within the request timeout |
| 2 | Validate the error response | Check that the response contains an error with a string message and no result<br>`{"error": {"code": "SdkMethodNotAvailable", "message": "<error message>"}}` | The API should return the error code `SdkMethodNotAvailable` and no result |

---

<a id="device_hdr"></a>
### TestCase Name
Device_hdr

### TestCase ID
FIREBOLT_API_DEVICE_06

### TestCase Objective
Verify that hdr10, hdr10Plus, dolbyVision and hlg are returned and are equal to the configured values. Suite case ID: `API_device_hdr`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the HDR API | Call the Firebolt API Device.hdr through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.hdr", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the HDR10 support | Check that the value at `/result/hdr10` is equal to the value configured as `hdr10` in the `device` section of the device configuration file | The hdr10 value should be equal to the configured value |
| 3 | Validate the HDR10 Plus support | Check that the value at `/result/hdr10Plus` is equal to the value configured as `hdr10Plus` in the `device` section of the device configuration file | The hdr10Plus value should be equal to the configured value |
| 4 | Validate the Dolby Vision support | Check that the value at `/result/dolbyVision` is equal to the value configured as `dolbyVision` in the `device` section of the device configuration file | The dolbyVision value should be equal to the configured value |
| 5 | Validate the HLG support | Check that the value at `/result/hlg` is equal to the value configured as `hlg` in the `device` section of the device configuration file | The hlg value should be equal to the configured value |

---

<a id="device_dolbyatmosexperienceavailable"></a>
### TestCase Name
Device_dolbyAtmosExperienceAvailable

### TestCase ID
FIREBOLT_API_DEVICE_07

### TestCase Objective
Verify that the Dolby Atmos experience availability is a boolean value equal to the configured value. Suite case ID: `API_device_dolbyAtmosExperienceAvailable`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the Dolby Atmos availability API | Call the Firebolt API Device.dolbyAtmosExperienceAvailable through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.dolbyAtmosExperienceAvailable", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the Dolby Atmos availability | Check that the value at `/result` is equal to the value configured as `dolbyAtmosExperienceAvailable` in the `device` section of the device configuration file | The Dolby Atmos experience availability should be equal to the configured value |

---

<a id="device_osname"></a>
### TestCase Name
Device_osName

### TestCase ID
FIREBOLT_API_DEVICE_08

### TestCase Objective
Verify that the operating system name is returned as a string. Suite case ID: `API_device_osName`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the OS name API | Call the Firebolt API Device.osName through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.osName", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the OS name | Check the type of the value at `/result` | The operating system name should be a string value |

---

<a id="device_osversion"></a>
### TestCase Name
Device_osVersion

### TestCase ID
FIREBOLT_API_DEVICE_09

### TestCase Objective
Verify that the operating system version is returned as a string. Suite case ID: `API_device_osVersion`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the OS version API | Call the Firebolt API Device.osVersion through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.osVersion", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the OS version | Check the type of the value at `/result` | The operating system version should be a string value |

---

<a id="device_firmware"></a>
### TestCase Name
Device_firmware

### TestCase ID
FIREBOLT_API_DEVICE_10

### TestCase Objective
Verify that the firmware matches the image name read from /version.txt on the device. Suite case ID: `API_device_firmware`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Read the firmware image name from the device | Run the command on the device over SSH and keep the output as the reference firmware<br>`sh -c "cat /version.txt \| grep imagename \| cut -d ':' -f2"` | The command should complete successfully |
| 2 | Validate the reference firmware | Check that the output of the command contains at least one character that is not a white space | The firmware image name read from the device should not be empty |
| 3 | Invoke the firmware API | Call the Firebolt API Device.firmware through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.firmware", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 4 | Validate the firmware | Check that the value at `/result` is equal to the firmware image name read in step 1 | The firmware returned by the API should be equal to the image name in `/version.txt` |

---

<a id="device_name"></a>
### TestCase Name
Device_name

### TestCase ID
FIREBOLT_API_DEVICE_11

### TestCase Objective
Verify that the device name is a string. Suite case ID: `API_device_name`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the device name API | Call the Firebolt API Device.name through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "device.name", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the device name | Check the type of the value at `/result` | The device name should be a string value |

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

**Estimated duration** : 3 mins

**Priority** : High

**Release Version** : M156

<div align="right"><a href="#testscript-name">Go to Top</a></div>
