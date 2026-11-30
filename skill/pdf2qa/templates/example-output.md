# Example output

Illustrative only. The questions and answers below are invented for this example and are not produced by the tool.

The CSV written by `pdf2qa.py` (with `-o qa.csv`):

```csv
question,answer
"What year was the company founded?","The company was founded in 1921 as a small glassmaking workshop."
"What fuel did the first furnace use?","The first furnace burned coal, delivered by a rail spur."
"Which product became the flagship in 1934?","The borosilicate glass formula called Velmite became the flagship product."
```

The `merge_pdfs.py` output prints a summary like this:

```
[INFO] Found 3 PDF files in ./pdf (sort: name)
[INFO] Added 'chapter-1.pdf' (12 pages)
[INFO] Added 'chapter-2.pdf' (9 pages)
[INFO] Added 'chapter-3.pdf' (15 pages)
-------------------------------------------------------
Files merged : 3
Total pages  : 36
Write time   : 0.2s
Output       : /path/to/dataset.pdf (0.4 MB)
```
