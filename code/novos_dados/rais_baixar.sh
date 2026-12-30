#!/bin/bash
# Baixa a Rais pública de 2024 (Ministério do Trabalho, FTP oficial) em segmentos. Cada segmento só vale com o tamanho exato.
cd "$(dirname "$0")/../../raw/novos_dados/rais" || exit 1; mkdir -p seg; export B=ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2024; S=67108864
T="NORTE:196258746 CENTRO_OESTE:343753235 NORDESTE:595420317 SUL:680693192 MG_ES_RJ:747149815 SP:1066197453"
um(){ IFS=: read n i f <<<"$1"; o=seg/$n.$(printf %03d $((i/67108864))); q=$((f-i+1))
 for k in 1 2 3 4 5 6; do [ "$(stat -c%s $o 2>/dev/null)" = $q ] && exit 0; curl -s --speed-limit 5000 --speed-time 60 -r $i-$f -o $o $B/RAIS_VINC_PUB_$n.7z; done; [ "$(stat -c%s $o)" = $q ] || echo "FALHOU $o"; }; export -f um
for x in $T; do n=${x%%:*}; t=${x##*:}; for ((i=0;i<t;i+=S)); do f=$((i+S-1)); ((f>=t)) && f=$((t-1)); echo $n:$i:$f; done; done | xargs -P 10 -I{} bash -c 'um {}'
for x in $T; do n=${x%%:*}; t=${x##*:}; cat seg/$n.* > 2024_$n.7z; [ "$(stat -c%s 2024_$n.7z)" = $t ] && { rm seg/$n.*; echo "ok $n"; } || echo "tamanho errado $n"; done
