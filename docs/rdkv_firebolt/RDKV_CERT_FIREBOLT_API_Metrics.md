## TestScript Name
RDKV_CERT_FIREBOLT_API_Metrics

## Table of Contents

1. [Objective](#objective)
2. [Plugin Pre-conditions](#plugin-pre-conditions)
3. [Test Cases](#test-cases)
   - [Metrics_ready](#metrics_ready)
   - [Metrics_signIn_negative](#metrics_signin_negative)
   - [Metrics_signOut_negative](#metrics_signout_negative)
   - [Metrics_startContent](#metrics_startcontent)
   - [Metrics_stopContent](#metrics_stopcontent)
   - [Metrics_page](#metrics_page)
   - [Metrics_error](#metrics_error)
   - [Metrics_mediaLoadStart](#metrics_medialoadstart)
   - [Metrics_mediaPlay](#metrics_mediaplay)
   - [Metrics_mediaPlaying](#metrics_mediaplaying)
   - [Metrics_mediaPause](#metrics_mediapause)
   - [Metrics_mediaWaiting](#metrics_mediawaiting)
   - [Metrics_mediaSeeking](#metrics_mediaseeking)
   - [Metrics_mediaSeeked](#metrics_mediaseeked)
   - [Metrics_mediaRateChanged](#metrics_mediaratechanged)
   - [Metrics_mediaRenditionChanged](#metrics_mediarenditionchanged)
   - [Metrics_mediaEnded](#metrics_mediaended)
   - [Metrics_event](#metrics_event)
   - [Metrics_appInfo](#metrics_appinfo)
4. [Plugin Post-conditions](#plugin-post-conditions)
5. [Test Attributes](#test-attributes)

## Objective

To validate the Firebolt **Metrics** API module on the device through the Firebolt certification application.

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

<a id="metrics_ready"></a>
### TestCase Name
Metrics_ready

### TestCase ID
FIREBOLT_API_METRICS_01

### TestCase Objective
Call Metrics.ready and verify that the acknowledgement is null. Suite case ID: `API_metrics_ready`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the ready API | Call the Firebolt API Metrics.ready through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.ready", "methodParams": {}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_signin_negative"></a>
### TestCase Name
Metrics_signIn_negative

### TestCase ID
FIREBOLT_API_METRICS_02

### TestCase Objective
Verify that the Metrics signIn API is not accessible via Firebolt Web. Suite case ID: `API_metrics_signIn`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the sign in API | Call the Firebolt API Metrics.signIn through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.signIn", "methodParams": {}}}` | The application should return a response to the request within the request timeout |
| 2 | Validate the error response | Check that the response contains an error with a string message and no result<br>`{"error": {"code": "SdkMethodNotAvailable", "message": "<error message>"}}` | The API should return the error code `SdkMethodNotAvailable` and no result |

---

<a id="metrics_signout_negative"></a>
### TestCase Name
Metrics_signOut_negative

### TestCase ID
FIREBOLT_API_METRICS_03

### TestCase Objective
Verify that the Metrics signOut API is not accessible via Firebolt Web. Suite case ID: `API_metrics_signOut`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the sign out API | Call the Firebolt API Metrics.signOut through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.signOut", "methodParams": {}}}` | The application should return a response to the request within the request timeout |
| 2 | Validate the error response | Check that the response contains an error with a string message and no result<br>`{"error": {"code": "SdkMethodNotAvailable", "message": "<error message>"}}` | The API should return the error code `SdkMethodNotAvailable` and no result |

---

<a id="metrics_startcontent"></a>
### TestCase Name
Metrics_startContent

### TestCase ID
FIREBOLT_API_METRICS_04

### TestCase Objective
Call Metrics.startContent and verify that the acknowledgement is null. Suite case ID: `API_metrics_startContent`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the start content API | Call the Firebolt API Metrics.startContent with an entity ID and an age policy through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.startContent", "methodParams": {"entityId": "content-1", "agePolicy": "app:adult"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_stopcontent"></a>
### TestCase Name
Metrics_stopContent

### TestCase ID
FIREBOLT_API_METRICS_05

### TestCase Objective
Call Metrics.stopContent and verify that the acknowledgement is null. Suite case ID: `API_metrics_stopContent`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the stop content API | Call the Firebolt API Metrics.stopContent with an entity ID and an age policy through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.stopContent", "methodParams": {"entityId": "content-1", "agePolicy": "app:adult"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_page"></a>
### TestCase Name
Metrics_page

### TestCase ID
FIREBOLT_API_METRICS_06

### TestCase Objective
Call Metrics.page and verify that the acknowledgement is null. Suite case ID: `API_metrics_page`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the page API | Call the Firebolt API Metrics.page with a page ID through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.page", "methodParams": {"pageId": "home"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_error"></a>
### TestCase Name
Metrics_error

### TestCase ID
FIREBOLT_API_METRICS_07

### TestCase Objective
Call Metrics.error and verify that the acknowledgement is null. Suite case ID: `API_metrics_error`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the error API | Call the Firebolt API Metrics.error with the error details through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.error", "methodParams": {"type": "other", "code": "ERR_0", "description": "Unspecified error", "visible": false, "parameters": {"retryCount": 0, "source": "player"}}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_medialoadstart"></a>
### TestCase Name
Metrics_mediaLoadStart

### TestCase ID
FIREBOLT_API_METRICS_08

### TestCase Objective
Call Metrics.mediaLoadStart and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaLoadStart`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media load start API | Call the Firebolt API Metrics.mediaLoadStart with an entity ID through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaLoadStart", "methodParams": {"entityId": "content-1"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediaplay"></a>
### TestCase Name
Metrics_mediaPlay

### TestCase ID
FIREBOLT_API_METRICS_09

### TestCase Objective
Call Metrics.mediaPlay and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaPlay`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media play API | Call the Firebolt API Metrics.mediaPlay with an entity ID through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaPlay", "methodParams": {"entityId": "content-1"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediaplaying"></a>
### TestCase Name
Metrics_mediaPlaying

### TestCase ID
FIREBOLT_API_METRICS_10

### TestCase Objective
Call Metrics.mediaPlaying and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaPlaying`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media playing API | Call the Firebolt API Metrics.mediaPlaying with an entity ID through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaPlaying", "methodParams": {"entityId": "content-1"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediapause"></a>
### TestCase Name
Metrics_mediaPause

### TestCase ID
FIREBOLT_API_METRICS_11

### TestCase Objective
Call Metrics.mediaPause and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaPause`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media pause API | Call the Firebolt API Metrics.mediaPause with an entity ID through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaPause", "methodParams": {"entityId": "content-1"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediawaiting"></a>
### TestCase Name
Metrics_mediaWaiting

### TestCase ID
FIREBOLT_API_METRICS_12

### TestCase Objective
Call Metrics.mediaWaiting and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaWaiting`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media waiting API | Call the Firebolt API Metrics.mediaWaiting with an entity ID through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaWaiting", "methodParams": {"entityId": "content-1"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediaseeking"></a>
### TestCase Name
Metrics_mediaSeeking

### TestCase ID
FIREBOLT_API_METRICS_13

### TestCase Objective
Call Metrics.mediaSeeking and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaSeeking`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media seeking API | Call the Firebolt API Metrics.mediaSeeking with an entity ID and a target position through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaSeeking", "methodParams": {"entityId": "content-1", "target": 0}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediaseeked"></a>
### TestCase Name
Metrics_mediaSeeked

### TestCase ID
FIREBOLT_API_METRICS_14

### TestCase Objective
Call Metrics.mediaSeeked and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaSeeked`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media seeked API | Call the Firebolt API Metrics.mediaSeeked with an entity ID and a position through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaSeeked", "methodParams": {"entityId": "content-1", "position": 0}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediaratechanged"></a>
### TestCase Name
Metrics_mediaRateChanged

### TestCase ID
FIREBOLT_API_METRICS_15

### TestCase Objective
Call Metrics.mediaRateChanged and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaRateChanged`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media rate changed API | Call the Firebolt API Metrics.mediaRateChanged with an entity ID and a rate through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaRateChanged", "methodParams": {"entityId": "content-1", "rate": 1}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediarenditionchanged"></a>
### TestCase Name
Metrics_mediaRenditionChanged

### TestCase ID
FIREBOLT_API_METRICS_16

### TestCase Objective
Call Metrics.mediaRenditionChanged and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaRenditionChanged`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media rendition changed API | Call the Firebolt API Metrics.mediaRenditionChanged with an entity ID and the rendition details through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaRenditionChanged", "methodParams": {"entityId": "content-1", "bitrate": 5000, "width": 1920, "height": 1080, "profile": "HDR10"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_mediaended"></a>
### TestCase Name
Metrics_mediaEnded

### TestCase ID
FIREBOLT_API_METRICS_17

### TestCase Objective
Call Metrics.mediaEnded and verify that the acknowledgement is null. Suite case ID: `API_metrics_mediaEnded`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the media ended API | Call the Firebolt API Metrics.mediaEnded with an entity ID through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.mediaEnded", "methodParams": {"entityId": "content-1"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_event"></a>
### TestCase Name
Metrics_event

### TestCase ID
FIREBOLT_API_METRICS_18

### TestCase Objective
Call Metrics.event and verify that the acknowledgement is null. Suite case ID: `API_metrics_event`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the event API | Call the Firebolt API Metrics.event with a schema and data through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.event", "methodParams": {"schema": "xrn:firebolt:metrics", "data": "{}"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

---

<a id="metrics_appinfo"></a>
### TestCase Name
Metrics_appInfo

### TestCase ID
FIREBOLT_API_METRICS_19

### TestCase Objective
Call Metrics.appInfo and verify that the acknowledgement is null. Suite case ID: `API_metrics_appInfo`

### Test Steps

| # | Step Name | Step Description | Expected Result |
| --- | --- | --- | --- |
| 1 | Invoke the app info API | Call the Firebolt API Metrics.appInfo with a build version through the Firebolt certification application<br>`{"task": "callMethod", "params": {"method": "metrics.appInfo", "methodParams": {"build": "1.0.0"}}}` | The API call should succeed and the response should contain a result without an error |
| 2 | Validate the acknowledgement | Check that the value at `/result` is equal to `null` | The result of the API should be null |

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
