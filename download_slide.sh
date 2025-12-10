#!/bin/bash

if [ $# -eq 0 ]
  then
    echo "No arguments supplied"
	exit 1
  else
    mkdir -p svg_embebidos
	mkdir -p svg_slides
    rm svg_embebidos/*
	rm svg_slides/*
	python3 test_v2.py $1
	python3 svg2pdf.py
	gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dPDFSETTINGS=/ebook \
-dNOPAUSE -dQUIET -dBATCH -sOutputFile="${2//|/}.pdf" tmp.pdf
	if [ $? -ne 0 ]; then
		echo "Error al crear el PDF"
		exit 1
	else
		echo "PDF creado correctamente: ${2//|/}.pdf"
		exit 0
	fi
fi

