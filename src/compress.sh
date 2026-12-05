#!/usr/bin/env bash
set -euo pipefail

for language in en fr mixed; do
	input_dir="src/audio/$language"
	output_dir="src/compressed/$language"
	mkdir -p "$output_dir"

	for input_file in "$input_dir"/*.wav; do
		[[ -f "$input_file" ]] || continue
		filename="${input_file##*/}"
		output_file="$output_dir/${filename%.wav}.mp3"
		ffmpeg -i "$input_file" -af "areverse,silenceremove=start_periods=1:start_threshold=-60dB,areverse" -b:a 64K "$output_file"
	done
done
