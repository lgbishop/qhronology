#!/usr/bin/env bash
PATH_INPUT="./"
THREADS=8
PATTERN=".diagram"

rm -f ./jobs-examples.txt
for f in $(find "$PATH_INPUT" -type f -name "*.py"); do
    echo "$f" >> ./jobs-examples.txt
done

# For when you want to test only specific files:
# rm -f ./jobs-examples.txt
# touch ./jobs-examples.txt
# echo "./algorithms/tomography_weak.py" >> ./jobs-examples.txt

mapfile -t jobs < ./jobs-examples.txt

for FILE in "${jobs[@]}"; do
    (
    NAME=$(basename $FILE)
    NAME="${NAME%.*}"
    PATH_RELATIVE=$(dirname $FILE)
    PATH_ABSOLUTE=$(realpath $FILE)

    echo $FILE
    NUM_OCCURRENCES=$(grep -c "$PATTERN" "$FILE")
    IFS=$'\n'
    LINES=($(grep "$PATTERN" "$FILE"))
    unset IFS

    for ((i=0;i<NUM_OCCURRENCES;i++)); do
        APPEND=""
        if [[ "${#LINES[@]}" -gt 1 ]]; then
            APPEND="${LINES[i]%.*}"
            NUM_DUPLICATES=$(echo ${LINES[@]} | grep -Fo "${APPEND}${PATTERN}" | wc -l)
            if [[ "$NUM_DUPLICATES" -gt 1 ]]; then
                COUNT=$(echo ${LINES[@]:0:i} | grep -Fo "${APPEND}${PATTERN}" | wc -l)
                APPEND="${LINES[i]%.*}_${COUNT}"
            fi
            APPEND="_${APPEND}"
        fi
        SCRIPT="${PATH_RELATIVE}/${NAME}${APPEND}-script.py"
        awk -v s="$PATTERN" -v n=$((i+1)) 'index($0, s) { c++; if (c != n) next } { print }' "$FILE" > "$SCRIPT"
        sed -i -e '/.print/d' "$SCRIPT"
        PYTHONPATH="$PYTHONPATH:$(pwd)/../../../../../qhronology/src/" /run/current-system/sw/bin/python -B "$SCRIPT" > "${PATH_RELATIVE}/${NAME}${APPEND}.txt" 2>&1
        # echo "$SCRIPT"
        rm -f "$SCRIPT"
    done

    ) &

    if (( $(jobs -p | wc -w) == $THREADS )); then
        wait -n
    fi
done
wait

rm -f ./jobs-examples.txt
