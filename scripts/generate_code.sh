#!/bin/bash
#
# Copyright (C) 2026 The Android Open Source Project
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

set -e

# Parse arguments
while [[ $# -gt 0 ]]; do
    key="$1"
    case $key in
        --registry)
        VK_XML="$2"
        shift; shift
        ;;
        --out-h)
        OUT_H="$2"
        shift; shift
        ;;
        --out-hpp)
        OUT_HPP="$2"
        shift; shift
        ;;
        --out-cpp)
        OUT_CPP="$2"
        shift; shift
        ;;
        *)
        echo "Unknown option: $1"
        exit 1
        ;;
    esac
done

if [ -z "$VK_XML" ]; then
    echo "Missing --registry"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

TMP_DIR=$(mktemp -d)
trap "rm -rf $TMP_DIR" EXIT

# Copy Android profiles
cp "$PROJECT_ROOT/profiles/VP_ANDROID_baseline_2021.json" "$TMP_DIR/"
cp "$PROJECT_ROOT/profiles/VP_ANDROID_baseline_2022.json" "$TMP_DIR/"

# Generate code
mkdir -p "$TMP_DIR/out_inc/vulkan" "$TMP_DIR/out_src"

python3 "$PROJECT_ROOT/scripts/gen_profiles_solution.py" \
    --api vulkan \
    --registry "$VK_XML" \
    --input "$TMP_DIR" \
    --input-filenames VP_ANDROID_baseline_2021.json,VP_ANDROID_baseline_2022.json \
    --output-library-inc "$TMP_DIR/out_inc/vulkan" \
    --output-library-src "$TMP_DIR/out_src" \
    --output-library-filename vulkan_profiles \
    --config release

# Copy to final destinations if requested
if [ -n "$OUT_H" ]; then
    mkdir -p "$(dirname "$OUT_H")"
    cp "$TMP_DIR/out_inc/vulkan/vulkan_profiles.h" "$OUT_H"
fi
if [ -n "$OUT_HPP" ]; then
    mkdir -p "$(dirname "$OUT_HPP")"
    cp "$TMP_DIR/out_inc/vulkan/vulkan_profiles.hpp" "$OUT_HPP"
fi
if [ -n "$OUT_CPP" ]; then
    mkdir -p "$(dirname "$OUT_CPP")"
    cp "$TMP_DIR/out_src/vulkan_profiles.cpp" "$OUT_CPP"
fi
