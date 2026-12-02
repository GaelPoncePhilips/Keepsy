#!/usr/bin/env bash
# Espera a que terminen las pasadas de generación y sube todo al NAS:
#  1) reintenta lo que haya fallado  2) carga los adolescentes (una sola vez)  3) subir.py (archivos + posts, álbumes, stories, etc.)
# Log: output/subida_final.log. Cualquier error corta el script; todo lo que toca la base va en transacciones.
set -euo pipefail
cd "$(dirname "$0")"
log() { echo "[$(date '+%F %T')] $*" | tee -a output/subida_final.log; }
while pgrep -f "scratchpad/segunda_pasada.sh" >/dev/null; do sleep 60; done
log "generación terminada; reintento de pendientes"
python3 -I generar.py --sin-video >> output/generar.log 2>&1
log "$(grep -c '✗' <(tail -n 4000 output/generar.log)) errores en el log reciente; $(ls output/*.png | wc -l) imágenes"
PSQL="ssh nas docker exec -i instragram-postgres psql -q -U admin -d instragram -v ON_ERROR_STOP=1"
if [ "$(ssh nas "docker exec instragram-postgres psql -U admin -d instragram -tA -c 'select count(*) from usuario where id=1000'")" = "0" ]; then
  log "cargando adolescentes (usuarios, follows, chats)"
  $PSQL < ../data/keepsy_adolescentes.sql
else
  log "adolescentes ya cargados, se saltea"
fi
log "subiendo media y SQL"
python3 -I subir.py 2>&1 | tee -a output/subida_final.log
log "LISTO"
