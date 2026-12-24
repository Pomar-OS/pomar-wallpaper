🇧🇷 Português · [🇺🇸 English](README.en.md)

# Pomar Plano de Fundo

O plano de fundo do jeito do Mac, nos Ajustes: fundos dinâmicos que seguem o sol, claro e escuro automáticos, cores, suas fotos, troca de imagem e a mesma imagem na tela de bloqueio.

Faz parte do **[Pomar OS](https://github.com/Pomar-OS/pomar-os)**, que dá o jeito do Mac a qualquer computador com Ubuntu 24.04, principalmente aos Macs antigos. O desenvolvimento acontece no `pomar-os`; este repositório é uma cópia sincronizada a cada versão, para quem quer estudar ou reaproveitar só este programa.

![Plano de Fundo](https://raw.githubusercontent.com/Pomar-OS/pomar-os/main/docs/imagens/plano-de-fundo.webp)

## O que faz

- Prévia da mesa no alto e seções com miniaturas: Dinâmicos, Paisagens, Terra, Abstratos, Cores e as suas pastas de fotos
- Aparência de cada fundo: Automático (segue o Modo Escuro), Dinâmico (muda ao longo do dia), Claro ou Escuro
- Fundo dinâmico pela posição do sol, calculada no próprio computador (sem internet), para a cidade do Clima ou o fuso horário
- Cores sólidas e "Cor personalizada…"; Adicionar Pasta… com as fotos em miniatura
- Trocar imagem: ao iniciar a sessão, ao despertar, a cada 5 segundos até todo dia, em ordem ou aleatória
- Ajuste da foto: Preencher a Tela, Ajustar à Tela, Esticar, Centralizar ou Lado a Lado, com a cor das laterais
- A tela de bloqueio usa o mesmo fundo; várias telas: uma imagem para todas ou uma por tela
- Atalhos como no Mac: botão direito na mesa ▸ Alterar Plano de Fundo…, Arquivos ▸ Serviços ▸ Definir Imagem como Plano de Fundo e Fotos ▸ Usar como Plano de Fundo
- Serviço leve (systemd do usuário): dorme até a próxima troca; também pela linha de comando, macbook-fundo

## Usar

O jeito mais simples é instalar o Pomar OS inteiro: veja o [guia de instalação](https://github.com/Pomar-OS/pomar-os/blob/main/docs/INSTALAR.md).

Para estudar ou rodar só este programa num Ubuntu 24.04 com KDE Plasma 5, o código está em `src/` (com `src/comum/`, a biblioteca comum dos apps). As dependências de cada app estão na etapa `75-macos.sh` do pomar-os.

Os nomes que aparecem na tela vêm do pacote de marca (`src/comum/marca.py`).

## Testes

Os arquivos `teste_*.py` rodam sem tela (`QT_QPA_PLATFORM=offscreen`), com dados e serviços falsos.

## Licença e autores

GPL-3.0. Criado por **Alan Grossi** e **Claude** (Anthropic), 2026.

