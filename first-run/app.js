(() => {
  "use strict";
  const F = FirstRunCheck;
  const get = id => document.getElementById(id);
  const copy = {
    title:["Find the right way to start your app.","Tìm cách chạy ứng dụng của bạn."],
    lede:["Got a web project from an AI builder or GitHub? Check the folder, package manager and start script before running a command.","Vừa tải dự án web từ công cụ AI hay GitHub? Xem nên mở thư mục nào, dùng công cụ cài gói gì và chạy lệnh nào."],
    "picker-title":["Open your project folder","Mở thư mục dự án"],
    "picker-description":["Unzip it first if it came as a ZIP. This page reads package manifests and recognises a few setup filenames locally.","Nếu tải tệp ZIP, hãy giải nén trước. Trang này đọc package.json và nhận diện một số tên tệp cấu hình ngay tại máy."],
    "pick-text":["Choose folder","Chọn thư mục"], demo:["Try a sample","Thử ví dụ"],
    privacy:["Nothing is uploaded. This page never runs project scripts or reads the contents of .env files.","Dữ liệu ở lại trên máy. Trang này không chạy script dự án hay đọc nội dung tệp .env."],
    "candidate-label":["Choose the app to inspect","Chọn ứng dụng cần kiểm tra"],
    "report-title":["What to do next","Bước tiếp theo"],
    "report-default":["Choose a folder or try the sample. Your setup notes will appear here.","Chọn thư mục hoặc thử ví dụ để xem hướng dẫn thiết lập."],
    "command-label":["Start script declared by this project","Lệnh khởi động dự án khai báo"],
    "command-note":["Run it from the indicated folder after reviewing the project and installing its dependencies.","Xem lại mã dự án và cài các thư viện phụ thuộc, sau đó chạy lệnh trong đúng thư mục."],
    save:["Download agent report","Tải báo cáo cho agent"],
    "export-note":["The JSON excludes file paths, project names, script bodies and environment values.","JSON loại bỏ đường dẫn, tên dự án, nội dung lệnh và giá trị biến môi trường."],
    footer:["A static check for Node.js projects. Check the installed Node version and try starting the app on your machine.","Báo cáo dựa trên cấu hình dự án Node.js. Hãy kiểm tra phiên bản Node và chạy thử ứng dụng trên máy của bạn."],
    "manifest-button":["Check only package.json","Chỉ kiểm tra package.json"],
    "folder-unavailable":["Folder picking is unavailable in this browser. Choose a package.json file to check the basics.","Trình duyệt này chưa hỗ trợ chọn thư mục. Anh có thể chọn riêng package.json để xem các khai báo cơ bản."],
    manifest_only:["Only the manifest was selected. Choose the folder to confirm the lockfile and the correct start directory.","Bạn chỉ chọn package.json. Chọn thư mục để kiểm tra lockfile và nơi chạy lệnh."],
    manifest_wrong_name:["Choose the file named package.json.","Hãy chọn đúng tệp tên package.json."],
    manifest_filename:["package.json","package.json"],
    reset:["Clear selection","Xóa lựa chọn"],
    source:["Download offline tool and source","Tải công cụ ngoại tuyến và mã nguồn"],
    "feedback-link":["Report a wrong result","Báo kết quả chưa đúng"],
    root:["Selected folder","Thư mục đã chọn"], selected:["Inspecting","Đang kiểm tra"], example:["Synthetic sample","Ví dụ giả lập"],
    folder:["Run from","Thư mục thao tác"], framework:["Framework","Framework"],
    manager:["Package manager","Công cụ cài gói"], node:["Node declaration","Yêu cầu Node khai báo"],
    script:["Start script","Script khởi động"], unknown:["Unknown","Chưa xác định"],
    checking:["Reading project metadata…","Đang đọc cấu hình dự án…"],
    many_apps:["Showing up to 12 apps. Pick a smaller folder to find the rest.","Hiển thị tối đa 12 ứng dụng. Chọn thư mục nhỏ hơn để thấy các ứng dụng còn lại."],
    no_app:["No package.json found. Choose the extracted app folder with its source files.","Chưa thấy package.json. Hãy chọn thư mục ứng dụng đã giải nén chứa mã nguồn."],
    too_many_files:["This folder has too many files. Choose the app folder or use a clean export without installed dependencies.","Thư mục có quá nhiều tệp. Hãy chọn thẳng thư mục ứng dụng hoặc bản xuất sạch chưa cài thư viện."],
    manifest_missing:["No package.json was found at this folder level.","Không thấy package.json ở cấp thư mục này."],
    manifest_unreadable:["This package.json could not be read or is too large for this check.","Không đọc được package.json hoặc tệp vượt giới hạn của công cụ."],
    manifest_invalid:["This package.json is not valid JSON. Ask an agent to check the syntax before installing anything.","package.json sai cú pháp JSON. Hãy nhờ agent kiểm tra cú pháp trước khi cài thư viện."],
    workspace_requires_review:["A workspace or a parent lockfile is present. Check the install root and the workspace-specific command with your agent.","Có dấu hiệu workspace hoặc lockfile ở thư mục cha. Hãy xác nhận thư mục cài thư viện và lệnh riêng của workspace với agent."],
    conflicting_lockfiles:["This folder has lockfiles for different package managers. Ask which one is authoritative.","Có lockfile của nhiều công cụ cài gói trong cùng thư mục. Hãy xác định công cụ dự án đang dùng."],
    manager_conflicts_with_lock:["The declared package manager and the lockfile disagree. Clarify which one belongs to the project.","Công cụ cài gói khai báo trong package.json khác với lockfile. Hãy xác định thông tin nào đúng."],
    manager_declaration_unrecognized:["The packageManager field is outside the supported formats. Check the project setup notes.","Trường packageManager dùng định dạng ngoài phạm vi hỗ trợ. Hãy xem hướng dẫn của dự án."],
    lockfile_missing:["No supported lockfile here. The dependency versions may vary across installs.","Không thấy lockfile được hỗ trợ. Phiên bản thư viện có thể thay đổi giữa các lần cài."],
    manager_unknown:["This folder does not identify a package manager. Ask the project owner which one to use.","Chưa xác định được công cụ cài gói. Hãy hỏi người cung cấp dự án."],
    start_script_missing:["This package.json has no dev or start script. Check whether you selected the app folder.","package.json chưa có script dev hoặc start. Hãy xem lại thư mục đã chọn."],
    node_requirement_unsupported:["The Node requirement is outside the format this check displays. Review engines.node with your agent.","Yêu cầu Node có định dạng ngoài phạm vi hiển thị. Hãy kiểm tra engines.node với agent."],
    environment_example_available:["An environment template is present. Review its instructions locally before creating any private configuration.","Có tệp mẫu biến môi trường. Hãy đọc nó tại máy trước khi tạo cấu hình riêng."],
    suspect_candidate:["Choose one app before using its start command.","Hãy chọn một ứng dụng trước khi dùng lệnh khởi động."],
    check_if_build_needed:["This project has a build script. Confirm whether it needs a build before starting.","Dự án có script build. Hãy xác nhận có cần build trước khi chạy start không."],
    no_findings:["The selected package has a clear package manager and start script.","Thư mục đã chọn có công cụ cài gói và script khởi động rõ ràng."]
  };
  const hints = ["example-app/package.json","example-app/pnpm-lock.yaml","example-app/.env.example"];
  const sample = JSON.stringify({packageManager:"pnpm@10.0.0",scripts:{dev:"vite",build:"vite build"},engines:{node:"^20.19.0 || >=22.12.0"},devDependencies:{vite:"^7.0.0"}});
  let vi = new URLSearchParams(location.search).get("lang") === "vi";
  let choice = null;
  let last = null;
  let message = null;
  let turn = 0;
  const t = key => copy[key]?.[vi?1:0] ?? key;

  function labels() {
    document.documentElement.lang = vi?"vi":"en";
    for (const [id,values] of Object.entries(copy)) if (get(id)) get(id).textContent=values[vi?1:0];
    get("lang").textContent = vi?"English":"Tiếng Việt";
    get("lang").lang = vi?"en":"vi";
  }

  function render() {
    get("report-default").hidden = Boolean(choice) || Boolean(message);
    get("feedback").textContent = message?t(message):"";
    get("detail").hidden = !last;
    get("selection").textContent = choice && last?.folder_kind ?
      t("selected")+" "+(choice.example?t("example"):(choice.manifestOnly?t("manifest_filename"):(choice.relative || t("root")))) : "";
    if (choice && get("candidate").options.length) {
      if (get("candidate").options[0].value==="") get("candidate").options[0].textContent=t("suspect_candidate");
      for (const option of get("candidate").options) if (option.dataset.root==="true") option.textContent=t("root");
    }
    get("reset").hidden=!choice && !message;
    if (!last) return;
    const meta = get("meta");
    meta.replaceChildren();
    if (last.folder_kind) {
      const values = {folder:choice.example?t("example"):(choice.manifestOnly?t("unknown"):(choice.relative || t("root"))),framework:last.framework,
        manager:last.package_manager,node:last.node_requirement,script:last.script};
      for (const [key,value] of Object.entries(values)) {
        const label=document.createElement("dt");
        const description=document.createElement("dd");
        label.textContent=t(key);
        description.textContent=value ?? t("unknown");
        meta.append(label,description);
      }
    }
    meta.hidden=!last.folder_kind;
    get("command-box").hidden=!last.command;
    get("command").textContent=last.command ?? "";
    const items = get("findings");
    items.replaceChildren();
    for (const code of last.findings.length?last.findings:["no_findings"]) {
      const item=document.createElement("li");
      item.textContent=t(code);
      items.append(item);
    }
    get("save").hidden=false;
    get("export-note").hidden=false;
  }

  function selection(files, example=false, manifestOnly=false) {
    turn++;
    last=null;
    message=null;
    choice=null;
    const select=get("candidate");
    select.replaceChildren();
    select.hidden=get("candidate-label").hidden=true;
    const listed=F.inventory(Object.keys(files));
    if (listed.error || !listed.candidates.length) {
      message=listed.error ?? "no_app";
      render();
      return;
    }
    choice={files,example,manifestOnly,listed,relative:null};
    if (listed.candidates.length===1 && !listed.truncated) {
      inspect(listed.candidates[0]);
      return;
    }
    const placeholder=new Option(t("suspect_candidate"),"");
    placeholder.disabled=true;
    select.append(placeholder);
    listed.candidates.forEach((relative,index)=>{
      const option=new Option(relative || t("root"),String(index));
      option.dataset.root=String(relative==="");
      select.append(option);
    });
    select.selectedIndex=0;
    select.hidden=get("candidate-label").hidden=false;
    message=listed.truncated?"many_apps":"suspect_candidate";
    render();
  }

  async function inspect(relative) {
    const request=++turn;
    const current=choice;
    current.relative=relative;
    message="checking";
    last=null;
    render();
    const manifests = [];
    const folders = relative.split("/");
    for (let i=0; i<folders.length && relative; i++) manifests.push(folders.slice(0,i).join("/"));
    const readManifest = async (path)=>{
      const value=current.files[path ? path+"/package.json":"package.json"];
      if (typeof value==="string") return value;
      if (!value || value.size>F.maxManifestBytes) throw Error();
      return value.text();
    };
    let result;
    try {
      const manifest=await readManifest(relative);
      let parentWorkspace=false;
      for (const parent of manifests) {
        const path=parent ? parent+"/package.json":"package.json";
        if (!current.listed.paths.has(path)) continue;
        try {
          const ancestor=JSON.parse((await readManifest(parent)).replace(/^\uFEFF/,""));
          parentWorkspace=parentWorkspace || (ancestor?.workspaces != null);
        } catch (_) { parentWorkspace=true; }
      }
      result=F.analyze({folder:relative,manifest,paths:current.listed.paths,parentWorkspace,manifestOnly:current.manifestOnly});
    } catch (_) { result=F.fail("manifest_unreadable"); }
    if (request!==turn) return;
    last=result;
    message=current.listed.truncated?"many_apps":null;
    render();
  }

  get("folder").addEventListener("change",event=>{
    const chosen=event.currentTarget.files;
    if (!chosen.length) return;
    if (chosen.length>30000) {
      turn++;
      choice=null;
      last=null;
      message="too_many_files";
      get("candidate").hidden=get("candidate-label").hidden=true;
      render();
    } else {
      const files=Object.create(null);
      for (const item of chosen) {
        const relative=item.webkitRelativePath.split("/").slice(1).join("/");
        if (relative) {
          files[relative] = item.name === "package.json" ? item : true;
        }
      }
      selection(files);
    }
    event.currentTarget.value="";
  });
  get("manifest").addEventListener("change",event=>{
    const file=event.currentTarget.files[0];
    if (!file) return;
    event.currentTarget.value="";
    if (file.name==="package.json") selection({"package.json":file},false,true);
    else {
      selection(Object.create(null));
      message="manifest_wrong_name";
      render();
    }
  });
  get("reset").addEventListener("click",()=>{
    selection(Object.create(null));
    message=null;
    render();
  });
  if (!("webkitdirectory" in get("folder"))) {
    get("folder").hidden=get("pick-button").hidden=true;
    get("folder-unavailable").hidden=false;
  }
  get("demo").addEventListener("click",()=>selection(Object.fromEntries(hints.map((path,index)=>[path,index?"":sample])),true));
  get("candidate").addEventListener("change",event=>inspect(choice.listed.candidates[Number(event.currentTarget.value)]));
  get("lang").addEventListener("click",()=>{vi=!vi;labels();render();});
  get("save").addEventListener("click",()=>{
    if (!last) return;
    const url=URL.createObjectURL(new Blob([JSON.stringify(F.report(last),null,2)+"\n"],{type:"application/json"}));
    const link=document.createElement("a");
    link.href=url;
    link.download="first-run-check.json";
    document.body.append(link);
    try {link.click();}
    finally {link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  });
  labels();
  render();
})();
