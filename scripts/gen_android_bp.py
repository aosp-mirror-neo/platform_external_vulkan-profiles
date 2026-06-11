# -*- coding: utf-8 -*-
# Copyright 2026 The Android Open Source Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
import subprocess

# === Target configuration ===
TARGET_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP_PATH = os.path.join(TARGET_DIR, "Android.bp")

# === Source configuration ===
SPEC_FILES = [
    "profiles/VP_ANDROID_baseline_2021.json",
    "profiles/VP_ANDROID_baseline_2022.json",
]
WILDCARD_DIRS = []
INCLUDE_EXTENSIONS = [".json"]
EXTRA_SRCS = [":vulkan_headers_registry_vvl"]

# === Template ===
DEFAULT_APPLICABLE_LICENSES = ['external_vulkan-profiles_license']

VISIBILITY = [':__subpackages__']

LICENSE_KINDS = ['SPDX-license-identifier-Apache-2.0']

LICENSE_TEXT = ['LICENSE']

OUT_1 = ['vulkan_profiles.cpp']

TOOL_FILES_1 = [
    "scripts/generate_code.sh",
    "scripts/gen_profiles_file.py",
    "scripts/gen_profiles_solution.py",
]

OUT_2 = [
    "vulkan/vulkan_profiles.h",
    "vulkan/vulkan_profiles.hpp",
]

TOOL_FILES_2 = [
    "scripts/generate_code.sh",
    "scripts/gen_profiles_file.py",
    "scripts/gen_profiles_solution.py",
]

GENERATED_SOURCES = ['vulkan_profiles_gen_src']

GENERATED_HEADERS = ['vulkan_profiles_gen_headers']

EXPORT_GENERATED_HEADERS = ['vulkan_profiles_gen_headers']

HEADER_LIBS = ['vulkan_headers_vvl']

EXPORT_HEADER_LIB_HEADERS = ['vulkan_headers_vvl']

CFLAGS = [
    "-Wno-error",
    "-Wno-unused-parameter",
    "-DVK_USE_PLATFORM_ANDROID_KHR",
]

TEMPLATE = """// Copyright (C) 2026 The Android Open Source Project
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

// WARNING: This is auto-generated file. Do not modify, since changes will
// be lost! Modify scripts/gen_android_bp.py instead.

package {
    default_applicable_licenses: [{DEFAULT_APPLICABLE_LICENSES}],
}

license {
    name: "external_vulkan-profiles_license",
    visibility: [{VISIBILITY}],
    license_kinds: [
{LICENSE_KINDS}    ],
    license_text: [
{LICENSE_TEXT}    ],
}

genrule {
    name: "vulkan_profiles_gen_src",
    srcs: [
{SRC_FILES}    ],
    out: [
{OUT_1}    ],
    tool_files: [
{TOOL_FILES_1}    ],
    cmd: "$(location scripts/generate_code.sh) --registry $(location :vulkan_headers_registry_vvl) --out-cpp $(out)",
}

genrule {
    name: "vulkan_profiles_gen_headers",
    srcs: [
{SRC_FILES}    ],
    out: [
{OUT_2}    ],
    tool_files: [
{TOOL_FILES_2}    ],
    cmd: "$(location scripts/generate_code.sh) --registry $(location :vulkan_headers_registry_vvl) --out-h $(genDir)/vulkan/vulkan_profiles.h --out-hpp $(genDir)/vulkan/vulkan_profiles.hpp",
}

cc_library_static {
    name: "libvulkan_profiles",
    generated_sources: [{GENERATED_SOURCES}],
    generated_headers: [{GENERATED_HEADERS}],
    export_generated_headers: [{EXPORT_GENERATED_HEADERS}],
    header_libs: [
{HEADER_LIBS}    ],
    export_header_lib_headers: [
{EXPORT_HEADER_LIB_HEADERS}    ],
    sdk_version: "current",
    stl: "libc++_static",
    cflags: [
{CFLAGS}    ],
}
"""


# === Helper functions ===
def getSourceFiles():
    sources = []

    # Add specific files
    for specFile in SPEC_FILES:
        absPath = os.path.join(TARGET_DIR, specFile)
        if os.path.exists(absPath):
            sources.append(specFile)
        else:
            print(f"Warning: Expected file {specFile} not found.")

    # Add files from wildcard dirs
    for wd in WILDCARD_DIRS:
        absWd = os.path.join(TARGET_DIR, wd)
        if os.path.exists(absWd):
            for f in sorted(os.listdir(absWd)):
                ext = os.path.splitext(f)[1]
                if ext in INCLUDE_EXTENSIONS:
                    sources.append(os.path.join(wd, f))
        else:
            print(f"Warning: Directory {wd} not found.")

    sources.sort()
    sources.extend(EXTRA_SRCS)
    return sources


def genBpStringList(items, is_single_line=False):
    if not items:
        return ""
    if is_single_line:
        return ", ".join(f'"{item}"' for item in items)
    return "".join(f'        "{item}",\n' for item in items)


# === Main ===
if __name__ == "__main__":
    if not os.path.exists(TARGET_DIR):
        raise SystemExit(f"Error: Repo root {TARGET_DIR} does not exist.")

    sourceFiles = getSourceFiles()

    bpContent = TEMPLATE.replace("{SRC_FILES}", genBpStringList(sourceFiles))
    bpContent = bpContent.replace("{CFLAGS}", genBpStringList(CFLAGS))
    bpContent = bpContent.replace("{EXPORT_HEADER_LIB_HEADERS}", genBpStringList(EXPORT_HEADER_LIB_HEADERS))
    bpContent = bpContent.replace("{HEADER_LIBS}", genBpStringList(HEADER_LIBS))
    bpContent = bpContent.replace("{EXPORT_GENERATED_HEADERS}", genBpStringList(EXPORT_GENERATED_HEADERS, is_single_line=True))
    bpContent = bpContent.replace("{GENERATED_HEADERS}", genBpStringList(GENERATED_HEADERS, is_single_line=True))
    bpContent = bpContent.replace("{GENERATED_SOURCES}", genBpStringList(GENERATED_SOURCES, is_single_line=True))
    bpContent = bpContent.replace("{TOOL_FILES_2}", genBpStringList(TOOL_FILES_2))
    bpContent = bpContent.replace("{OUT_2}", genBpStringList(OUT_2))
    bpContent = bpContent.replace("{TOOL_FILES_1}", genBpStringList(TOOL_FILES_1))
    bpContent = bpContent.replace("{OUT_1}", genBpStringList(OUT_1))
    bpContent = bpContent.replace("{LICENSE_TEXT}", genBpStringList(LICENSE_TEXT))
    bpContent = bpContent.replace("{LICENSE_KINDS}", genBpStringList(LICENSE_KINDS))
    bpContent = bpContent.replace("{VISIBILITY}", genBpStringList(VISIBILITY, is_single_line=True))
    bpContent = bpContent.replace("{DEFAULT_APPLICABLE_LICENSES}", genBpStringList(DEFAULT_APPLICABLE_LICENSES, is_single_line=True))

    with open(BP_PATH, "w") as f:
        f.write(bpContent)

    try:
        subprocess.run(["bpfmt", "-w", BP_PATH], check=True)
        print(f"Generated and formatted {BP_PATH}")
    except FileNotFoundError:
        print(f"Generated {BP_PATH} (bpfmt not found for formatting)")
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"Failed to format {BP_PATH}: {e}")
