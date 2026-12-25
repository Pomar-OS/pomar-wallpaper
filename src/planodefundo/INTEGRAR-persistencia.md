# Integrar: o plano de fundo escolhido sobrevive ao reinício (venha de onde vier)

## O defeito (MacBook, 24/12)
"Troquei o plano de fundo; ao reiniciar não salvou." Três causas, todas reproduzidas na VM:

1. **Escolha feita fora do macbook-fundo era desfeita.** O diálogo do próprio Plasma ("Configurar Área de
   Trabalho e Papel de Parede"), o `plasma-apply-wallpaperimage` e apps de terceiros gravam só no appletsrc. O
   `~/.config/macbook-fundo.json` continuava com a escolha antiga, e o serviço a pintava de novo na primeira
   troca claro/escuro, no próximo quadro do dinâmico, na troca da pasta ou ao reinstalar.
2. **`macbook-layout` pintava o MacTahoe direto no Plasma** (primeiro login, cada `75-macos`, "Restaurar"). O
   estado do macbook-fundo dizia "já aplicado" e ele não repintava: a mesa ficava no MacTahoe-Dark mesmo com
   outra escolha gravada. É exatamente o `Image=…/MacTahoe-Dark/contents/images/3840x2160.jpeg` visto no Mac.
3. "Restaurar a aparência padrão" (módulo Aparência) e "Usar o padrão" chamam `macbook-fundo padrao` de
   propósito: gravam MacTahoe Automático no JSON. O JSON do Mac (padrão, gravado 3 min depois do login) e o
   appletsrc (MacTahoe-Dark do macbook-layout) batem com esse botão ter sido usado às 18:26 (talvez para
   consertar os ícones). Isso é intencional e não foi mudado. Fica a cargo da sessão principal decidir se o
   Restaurar deve manter o fundo do usuário.

## A correção (já nos arquivos)
- `planodefundo/macbook-fundo`: uma só fonte da verdade, a **última escolha do usuário**, venha de onde vier.
  - `ler_mesa()` lê o que o Plasma mostra de fato em cada tela (evaluateScript: plugin, Image/Color, FillMode).
  - O estado guarda o que estava pintado por tela (`mesa`). Se o Plasma mostra outra coisa, alguém escolheu por
    fora: `escolha_do_plasma()` vira escolha gravada (imagem de pacote → o pacote, Automático se é a variante do
    modo atual, senão Claro/Escuro; pasta de pacote → o pacote; outra imagem → arquivo com o ajuste; cor
    `r,g,b`/`#hex` → cor; outro plugin (apresentação, imagem do dia) → `plasma`, que ele não pinta por cima).
    A tela de bloqueio acompanha.
  - Sem registro (estado antigo, tela nova, pintura do macbook-layout antigo): a escolha gravada é pintada de
    novo (antes, o "já aplicado" deixava a mesa errada para sempre).
  - Escolha feita pelo macbook-fundo (Ajustes, Arquivos, Fotos, menu da mesa, `aplicar`, `opcoes`, `padrao`,
    `todas-as-telas`) esquece o registro: ela é a mais nova e vence uma mudança de fora ainda não adotada.
  - O serviço olha a data do appletsrc a cada 20 s (um `stat`, nada mais) e adota em segundos. No login,
    `estado` (abrir os Ajustes) e claro/escuro, a verificação também acontece.
- `macos/macbook-layout`: com o macbook-fundo instalado, não pinta o fundo; no fim chama
  `macbook-fundo atualizar --motivo login --forcar`. Sem ele, segue como era.

## Instalação
Nada novo em 75-macos.sh: as linhas que já instalam `/usr/local/bin/macbook-fundo` (247-250) e
`/usr/local/bin/macbook-layout` (89) e reiniciam o serviço (426) levam as versões novas. Basta rodar
`bash scripts/local/run.sh 75-macos`. O estado antigo é migrado sozinho (sem `mesa`: repinta a escolha gravada).

## Linhas para 85-testes.sh (logo depois de "Plano de Fundo: mesa e bloqueio iguais")
```bash
chk "Plano de Fundo: adota escolha feita por fora" "grep -q 'def escolha_do_plasma' /usr/local/bin/macbook-fundo"
chk "Plano de Fundo: layout não pinta por cima"    "grep -q 'PINTAR=0' /usr/local/bin/macbook-layout"
chk "Plano de Fundo: mesa = escolha gravada"       "sess python3 -c 'import json,os,sys; e=json.load(open(os.path.expanduser(\"~/.local/state/macbook-fundo.json\")))[\"telas\"]; d=(e.get(\"todas\") or e[\"tela0\"])[\"desenho\"]; t=open(os.path.expanduser(\"~/.config/plasma-org.kde.plasma.desktop-appletsrc\")).read(); sys.exit(0 if (d.get(\"imagem\") or d.get(\"cor\") or \"\") in t else 1)'"
# Ida e volta na sessão de verdade: escolhe pelo Plasma, "reinicia" o serviço, troca claro/escuro e confere; depois
# devolve a escolha do usuário (JSON copiado e repintado).
fundo_persiste(){
  local J=$C/macbook-fundo.json B=/tmp/fundo-$$.json I m todas ok=1
  I=$(ls /usr/share/wallpapers/Pomar-FotoLagoEspelho/contents/images/* 2>/dev/null | head -1); [ -n "$I" ] || return 0
  m=$(cat $C/macbook-aparencia 2>/dev/null || echo claro); cp "$J" "$B" 2>/dev/null
  sess plasma-apply-wallpaperimage "$I" >/dev/null 2>&1
  sess systemctl --user restart macbook-fundo.service; sleep 4
  grep -q Pomar-FotoLagoEspelho "$J" || ok=0
  sess macbook-fundo atualizar --motivo aparencia --modo "$([ "$m" = escuro ] && echo claro || echo escuro)" >/dev/null
  sess macbook-fundo atualizar --motivo aparencia --modo "$m" >/dev/null
  grep -q 'Pomar-FotoLagoEspelho' $C/plasma-org.kde.plasma.desktop-appletsrc || ok=0
  grep -q 'Pomar-FotoLagoEspelho' $C/kscreenlockerrc || ok=0
  if [ -f "$B" ]; then cp "$B" "$J"; chown "$U" "$J"; rm -f "$B"
     todas=$(python3 -c 'import json,sys; print("sim" if json.load(open(sys.argv[1])).get("todas_as_telas", True) else "nao")' "$J")
     sess macbook-fundo todas-as-telas "$todas" >/dev/null; fi     # repinta a escolha do usuário
  [ $ok = 1 ]
}
chk "Plano de Fundo: escolha no Plasma sobrevive ao reinício e ao claro/escuro" "fundo_persiste"
```

## docs/DECISOES.md
| Data | Decisão | Motivo |
|---|---|---|
| 2026-12-24 | O macbook-fundo adota o fundo escolhido por fora (diálogo do Plasma, plasma-apply-wallpaperimage): compara o que o Plasma mostra com o que ele pintou por último e grava a mudança como escolha | Uma só fonte da verdade: a última escolha do usuário, de qualquer interface. Antes o serviço repintava a escolha antiga no claro/escuro, no quadro do dinâmico ou ao reinstalar |
| 2026-12-24 | O macbook-layout não pinta mais o fundo quando o macbook-fundo existe; pede `atualizar --forcar` | Pintava o MacTahoe por cima da escolha a cada instalação e no primeiro login |

## Testes
`python3 planodefundo/teste_fundo.py`: 35/35 (9 casos novos: Plasma → reinício → claro/escuro; variantes do
MacTahoe e pasta de pacote; cor `r,g,b` e plugin de fora; pintura sem registro e tela nova; dinâmico e pasta não
pintam por cima; a própria pintura não vira escolha e a última vence (Plasma → Ajustes → Plasma, `estado`);
várias telas; serviço adota sozinho pela data do appletsrc; macbook-layout não pinta com o macbook-fundo).
