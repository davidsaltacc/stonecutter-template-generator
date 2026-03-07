import shutil
import os
import requests
import json
import xmltodict
import pathlib

RUN_TEST = False

mod_name = input("Mod Name: ") if not RUN_TEST else "Test Mod"
mod_id = input("Mod Id: ") if not RUN_TEST else "testm"
mod_version = input("Mod Version: ") if not RUN_TEST else "0.6.9"
mod_author = input("Mod Author: ") if not RUN_TEST else "justacoder"
mod_license = input("Mod License: ") if not RUN_TEST else "MIT"
mod_description = input("Mod Description: ") if not RUN_TEST else "A test mod to test things"

print("------------")

project_package = input("Root Java Project Package: ") if not RUN_TEST else "net.justacoder.testmod"
main_class = input("Main Entrypoint Class Name: ") if not RUN_TEST else "TMMain"

print("------------")

supported_versions = input("Supported MC Versions (comma-seperated): ").replace(" ", "").split(",") if not RUN_TEST else [ "1.20.1", "1.21.1" ]
primary_version = input("Primary MC Version (usually latest): ") if not RUN_TEST else "1.21.1"

print("------------")

all_fabric_loader_versions = json.loads(requests.get("https://meta.fabricmc.net/v2/versions/loader").content)
fabric_loader_version = None

fabric_api_versions = { id.split("+")[1]: id for id in xmltodict.parse(requests.get("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml").content)["metadata"]["versioning"]["versions"]["version"] }

for v in all_fabric_loader_versions:
    if v["stable"]:
        fabric_loader_version = v["version"]
        
generated_folder = mod_id + "-template-generated"

shutil.copytree("_template", generated_folder, dirs_exist_ok = True)

for (root, dirs, files) in os.walk(generated_folder, topdown = False): 
    for file in files:
        with open(os.path.join(root, file), "r+", encoding = "utf8") as f:
            try:
                content = f.read()
            except:
                continue
            
            content = content.replace("!!MOD_NAME!!", mod_name)
            content = content.replace("!!MOD_ID!!", mod_id)
            content = content.replace("!!MOD_VERSION!!", mod_version)
            content = content.replace("!!MOD_DESCRIPTION!!", mod_description)
            content = content.replace("!!LICENSE!!", mod_license)
            content = content.replace("!!JAVA_ROOT_PROJECT_PACKAGE!!", project_package)
            content = content.replace("!!MAIN_ENTRYPOINT_CLASS_NAME!!", main_class)
            content = content.replace("!!AUTHOR!!", main_class)
            content = content.replace("!!VERSION_CONTROL_SYSTEM_VERSION!!", '"' + primary_version + '"')
            content = content.replace("!!FABRIC_LOADER_VERSION!!", fabric_loader_version)
            content = content.replace("!!COMMA_SEPERATED_SUPPORTED_VERSIONS!!", ", ".join([ '"' + v + '"' for v in supported_versions ]))
            
            f.seek(0)
            f.write(content)
            f.truncate()
    
    for path in dirs + files:
        new_path = path
        
        new_path = new_path.replace("JAVA_ROOT_PROJECT_PACKAGE_FOLDER", project_package.replace(".", "\\"))
        new_path = new_path.replace("MOD_ID", mod_id)
        new_path = new_path.replace("MAIN_ENTRYPOINT_CLASS_NAME", main_class)

        if path == new_path:
            continue
        
        joined = os.path.join(root, new_path)
        if (os.path.isdir(os.path.join(root, path))):
            os.makedirs(os.path.abspath(os.path.join(joined, os.pardir)), exist_ok = True)
        os.rename(os.path.join(root, path), joined)

common_compatible_versions = [
    ("1.21.11"),
    ("1.21.10", "1.21.9"),
    ("1.21.8", "1.21.7", "1.21.6"),
    ("1.21.5"),
    ("1.21.4"),
    ("1.21.3", "1.21.2"),
    ("1.21.1", "1.21"),
    ("1.20.6", "1.20.5"),
    ("1.20.4", "1.20.3"),
    ("1.20.2"),
    ("1.20.1", "1.20"),
    ("1.19.4"),
    ("1.19.3"),
    ("1.19.2", "1.19.1", "1.19"),
    ("1.18.2", "1.18.1", "1.18"),
    ("1.17.1", "1.17"),
    ("1.16.5", "1.16.4", "1.16.3", "1.16.2"),
]

for version in supported_versions:
    folder = os.path.join(generated_folder, "versions/" + version)
    os.makedirs(folder, exist_ok = True)
    
    with open(os.path.join(folder, "gradle.properties"), "w", encoding = "utf8") as f:

        f.write("deps.fabric_api=" + fabric_api_versions[version] + "\n")
        f.write("deps.yarn_mappings=" + json.loads(requests.get("https://meta.fabricmc.net/v2/versions/yarn/" + version).content)[0]["version"] + "\n")
        f.write("mod.mc_title=" + version + "\n")

        compatible_versions = [ version ]
        for group in common_compatible_versions:
            if version in group:
                compatible_versions = group
                break
        
        f.write("mod.mod.mc_targets=" + (" ".join(compatible_versions) if len(compatible_versions) > 1 else compatible_versions[0]) + "\n")
    
        if len(compatible_versions) > 1:
            f.write("mod.mc_dep=>=" + compatible_versions[-1] + " <=" + compatible_versions[0] + "\n")
        else:
            f.write("mod.mc_dep=" + version)