# First Run Check 0.1.0

A free, static Web Growth Guard tool for diagnosing the first startup of a Node.js app. Available in English and Vietnamese.

1. Open [the live tool](https://autominhlinh.github.io/web-growth-guard/first-run/) or unzip the offline package and open index.html in a current desktop Chromium browser.
2. Try the sample or choose the extracted project folder. If several apps appear, select the app you want. You can also check only package.json to see basic declarations.
3. Review the displayed folder, package manager and Node requirement. The command is a reference to the declared dev or start script. Check the project's docs, scripts and dependencies before running it. In package.json-only mode the tool omits the command because it cannot see the lockfile or installation root.
4. Download the JSON if you want to share the findings with an agent. Check it before sharing. A report describes declared metadata and cannot confirm installation, runtime compatibility or successful startup.

The page reads selected package.json files, checks other setup files by name and performs no network requests with project data. The JSON omits paths, project names, script bodies and environment values. Select **Clear selection** to discard the current result.

[Report a reproducible problem](https://github.com/autominhlinh/web-growth-guard/issues/new?title=%5BFirst%20Run%20Check%5D%20). Include the browser, OS, input mode, expected result and actual finding codes. An example using synthetic data is enough. MIT license.
