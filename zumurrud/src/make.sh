#!/bin/sh
# يبني كل شي من الصفر: ./make.sh [python]
set -e; cd "$(dirname "$0")"; PY=${1:-python3}
$PY flat.py       # الأعمال المسطّحة  -> packaging/
$PY mock.py       # التركيب عالصور    -> mockups/
$PY export.py     # نسخ الشعار        -> logo/ و patterns/
$PY board_logo.py # لوحة الشعار
$PY book.py       # الكتاب            -> زمرد-دليل-الهوية.pdf
