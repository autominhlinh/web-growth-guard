/* First Run Check. Input is project metadata selected by the user. */
(function attach(root) {
  "use strict";
  const locks = new Map([
    ["package-lock.json","npm"], ["npm-shrinkwrap.json","npm"],
    ["pnpm-lock.yaml","pnpm"], ["yarn.lock","yarn"], ["bun.lock","bun"], ["bun.lockb","bun"]
  ]);
  const ignored = new Set(["node_modules",".git","dist","build",".next",".turbo",".pnpm-store","vendor","coverage"]);
  const managers = ["npm","pnpm","yarn","bun"];
  const maxFiles = 30000;
  const maxManifestBytes = 262144;
  const maxCandidates = 12;
  const own = (object,key) => Object.hasOwn(object,key);
  const object = value => value !== null && typeof value === "object" && !Array.isArray(value);
  const validPart = value => value && value.length <= 255 && !/[\\:\u0000-\u001f\u007f]/.test(value) && value !== "." && value !== "..";

  function inventory(paths) {
    if (!Array.isArray(paths) || paths.length > maxFiles) return {error:"too_many_files"};
    const unique = new Set();
    for (const path of paths) {
      if (typeof path !== "string" || path.length > 2048) continue;
      const parts = path.split("/");
      if (!parts.every(validPart) || parts.some(part=>ignored.has(part))) continue;
      unique.add(path);
    }
    const candidates = [...unique].filter(path=>path.split("/").at(-1)==="package.json")
      .map(path=>path.split("/").slice(0,-1).join("/"))
      .sort((a,b)=>a<b?-1:a>b?1:0);
    return {candidates:candidates.slice(0,maxCandidates),truncated:candidates.length>maxCandidates,paths:unique};
  }

  function analyze(input) {
    const {folder, manifest, paths} = input;
    if (!(paths instanceof Set) || !paths.has(folder ? folder+"/package.json":"package.json")) {
      return fail("manifest_missing");
    }
    if (typeof manifest !== "string" || manifest.length > maxManifestBytes) {
      return fail("manifest_unreadable");
    }
    let pkg;
    try { pkg = JSON.parse(manifest.replace(/^\uFEFF/,"")); }
    catch (_) { return fail("manifest_invalid"); }
    if (!object(pkg)) return fail("manifest_invalid");

    const findings = [];
    const prefix = folder ? folder+"/":"";
    const localLockManagers = [...new Set([...locks].filter(([file])=>paths.has(prefix+file)).map(([,manager])=>manager))];
    const parentPrefixes = folder ? [""].concat(folder.split("/").slice(0,-1).map((_,idx,parts)=>parts.slice(0,idx+1).join("/")+"/")) : [];
    const possibleWorkspace = Boolean(input.parentWorkspace) || object(pkg.workspaces) ||
      Array.isArray(pkg.workspaces) || paths.has(prefix+"pnpm-workspace.yaml") ||
      parentPrefixes.some(parent=>paths.has(parent+"pnpm-workspace.yaml") ||
        [...locks.keys()].some(file=>paths.has(parent+file)));
    const framework = ["next","vite"].find(key=>["dependencies","devDependencies"].some(field=>object(pkg[field]) && own(pkg[field],key))) || "node";
    const result = {framework,package_manager:null,manager_source:null,node_requirement:null,
      folder_kind:folder?"subfolder":"selected_folder",script:null,command:null,findings};
    let declared = null;
    if (own(pkg,"packageManager")) {
      const pin = typeof pkg.packageManager === "string" ?
        /^(npm|pnpm|yarn|bun)@([1-9]\d{0,3}|0)\.\d{1,4}\.\d{1,4}(?:-[0-9A-Za-z.-]{1,50})?(?:\+[0-9A-Za-z.-]{1,200})?$/.exec(pkg.packageManager) : null;
      if (!pin) findings.push("manager_declaration_unrecognized");
      else declared = pin[1];
    }

    if (possibleWorkspace) findings.push("workspace_requires_review");
    if (input.manifestOnly) findings.push("manifest_only");
    if (localLockManagers.length > 1) findings.push("conflicting_lockfiles");
    if (declared && localLockManagers.length === 1 && declared !== localLockManagers[0]) {
      findings.push("manager_conflicts_with_lock");
    }
    if (localLockManagers.length === 0) findings.push("lockfile_missing");
    if (declared) {
      result.package_manager = declared;
      result.manager_source = "manifest";
    } else if (localLockManagers.length === 1) {
      result.package_manager = localLockManagers[0];
      result.manager_source = "lockfile";
    } else if (localLockManagers.length === 0) findings.push("manager_unknown");

    const requirement = object(pkg.engines) ? pkg.engines.node : undefined;
    if (typeof requirement === "string" && requirement.length <= 80 &&
        /\d/.test(requirement) && /^[\d<>=~^| *,.\t-]+$/u.test(requirement)) {
      result.node_requirement = requirement.trim().replace(/\s+/g," ");
    } else if (requirement != null) findings.push("node_requirement_unsupported");

    if (object(pkg.scripts)) {
      for (const key of ["dev","start"]) {
        if (typeof pkg.scripts[key]==="string" && pkg.scripts[key].trim()) {
          result.script = key;
          break;
        }
      }
    }
    if (!result.script) findings.push("start_script_missing");
    if (result.script === "start" && typeof pkg.scripts.build === "string" && pkg.scripts.build.trim()) {
      findings.push("check_if_build_needed");
    }

    if ([".env.example",".env.sample",".env.template"].some(file=>paths.has(prefix+file))) {
      findings.push("environment_example_available");
    }

    if (result.package_manager && result.script && !findings.some(code=>[
        "manager_declaration_unrecognized","workspace_requires_review","manifest_only",
        "conflicting_lockfiles","manager_conflicts_with_lock"
      ].includes(code))) {
      result.command = result.package_manager+" run "+result.script;
    }
    return result;
  }

  function fail(code) {
    return {framework:null,package_manager:null,manager_source:null,node_requirement:null,
      folder_kind:null,script:null,command:null,findings:[code]};
  }

  function report(result) {
    // Copy only supported fields. The exporter never sees the manifest or file inventory.
    return {
      format:"first-run-check/v1",
      version:"0.1.0",
      status:"static_metadata_only",
      framework:result.framework,
      package_manager:result.package_manager,
      manager_source:result.manager_source,
      node_requirement:result.node_requirement,
      folder_kind:result.folder_kind,
      script:result.script,
      command:result.command,
      findings:[...result.findings]
    };
  }
  const api = {inventory, analyze, report, fail, maxManifestBytes};
  if (typeof module==="object" && module.exports) module.exports=api;
  else root.FirstRunCheck=api;
})(globalThis);
