# snapmaker-cores
Informe as 4 cores instaladas na impressora e veja os modelos do Snapmaker Space (space.snapmaker.com) cujas cores se encaixam nelas.

1. `python crawler.py --limit 50` (teste) e depois `python crawler.py` (indexa ~4.000 modelos, ~1h40 a 1,5 s/pagina; retoma se interrompido)
2. `python server.py` e abra http://127.0.0.1:8765

Python 3.8+, sem dependencias externas. Cada cor do modelo e atribuida a um extrusor distinto (otimo por permutacao), com distancia CIEDE2000 ponderada pelo peso de filamento. O download do 3MF e feito no proprio site (exige login): o link do card abre a pagina do modelo.
Respeita o robots.txt (so le /en/model/ e o sitemap). Uso pessoal: a licenca dos modelos proibe redistribuir arquivos.
