#!/usr/bin/env python3
"""Testes do Plano de Fundo (macbook-fundo), com pacotes de mentira, uma casa falsa e um Plasma falso.
Nunca toca no fundo de uma sessão de verdade: os scripts do Plasma vão para um arquivo (MACBOOK_FUNDO_PLASMA).
Uso: python3 teste_fundo.py [caminho/do/macbook-fundo]     SO=trecho filtra os casos."""
import io
import json
import os
import random
import shutil
import sys
import tempfile
import traceback
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timedelta, timezone
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
AQUI = Path(__file__).resolve().parent
MOD = Path(sys.argv[1] if len(sys.argv) > 1 else AQUI / 'macbook-fundo')
BASE = Path(tempfile.mkdtemp(prefix='teste-fundo-'))
CASA = BASE / 'casa'
PAC = BASE / 'wallpapers'
PLASMA = BASE / 'plasma.js'
MESA = BASE / 'mesa.json'          # o que o Plasma "mostra" (MACBOOK_FUNDO_MESA), nos casos de persistência
for v in ('XDG_CONFIG_HOME', 'XDG_STATE_HOME', 'XDG_DATA_HOME', 'MACBOOK_FUNDO_AGORA', 'TZ', 'MARCA'):
    os.environ.pop(v, None)
os.environ.update(HOME=str(CASA), XDG_RUNTIME_DIR=str(BASE / 'run'), MACBOOK_FUNDO_DIRS=str(PAC),
                  MACBOOK_FUNDO_PLASMA=str(PLASMA), MACBOOK_FUNDO_FUSO='America/Sao_Paulo',
                  MACBOOK_FUNDO_NOTIF=str(BASE / 'notif.json'), POMAR_MARCA_DIR=str(BASE / 'marca'))
(BASE / 'run').mkdir(parents=True)
_l = SourceFileLoader('macbook_fundo', str(MOD))
f = module_from_spec(spec_from_loader('macbook_fundo', _l))
_l.exec_module(f)
casos = []

# Quadros como os do pacote dinâmico do Pomar (8, da madrugada à noite)
QUADROS = [('00', '05:00', -12, 'subindo', True), ('01', '06:00', -4, 'subindo', True),
           ('02', '06:40', 0, 'subindo', False), ('03', '09:00', 20, 'subindo', False),
           ('04', '12:00', 45, 'subindo', False), ('05', '15:00', 20, 'descendo', False),
           ('06', '17:40', 0, 'descendo', False), ('07', '19:00', -6, 'descendo', True)]


def caso(fn):
    casos.append(fn)
    return fn


def jpg(caminho, cor='#808080'):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(b'\xff\xd8\xff\xe0' + cor.encode() + b'\xff\xd9')   # basta existir


def pacote(ident, categoria, escuro=True, dinamico=False, nome=None, ordem=1, json_meta=True):
    d = PAC / ident
    if json_meta:
        meta = {'KPlugin': {'Id': ident, 'Name': nome or ident, 'Name[en]': nome or ident, 'License': 'CC0-1.0'}}
        if categoria:
            meta['X-Pomar'] = {'categoria': categoria, 'ordem': ordem, 'autor': 'Teste', 'licenca': 'CC0-1.0',
                               'fonte': 'gerado', 'cor_media': '#336699'}
        d.mkdir(parents=True, exist_ok=True)
        (d / 'metadata.json').write_text(json.dumps(meta))
    else:
        d.mkdir(parents=True, exist_ok=True)
        (d / 'metadata.desktop').write_text(f'[Desktop Entry]\nName={nome or ident}\n')
    jpg(d / 'contents/images/2880x1800.jpg')
    jpg(d / 'contents/images/1280x800.jpg')
    if escuro:
        jpg(d / 'contents/images_dark/2880x1800.jpg', '#000')
    jpg(d / 'contents/screenshot.jpg')
    if dinamico:
        qs = []
        for n, h, s, fase, esc in QUADROS:
            jpg(d / f'contents/dinamico/{n}.jpg')
            qs.append({'arquivo': f'dinamico/{n}.jpg', 'hora': h, 'sol': s, 'fase': fase, 'escuro': esc})
        (d / 'contents/dinamico.json').write_text(json.dumps({'quadros': qs}))
    return d


def montar():
    """Casa e pacotes do zero a cada caso."""
    for p in (CASA, PAC, BASE / 'marca', BASE / 'fotos'):
        shutil.rmtree(p, ignore_errors=True)
    for p in (BASE / 'notif.json', PLASMA, MESA):
        p.unlink(missing_ok=True)
    os.environ.pop('MACBOOK_FUNDO_MESA', None)
    (CASA / '.config').mkdir(parents=True)
    pacote('MacTahoe', None, escuro=True, json_meta=False)
    pacote('MacTahoe-Light', None, escuro=False)
    pacote('MacTahoe-Dark', None, escuro=False)
    pacote('Pomar-Pomar', 'dinamico', escuro=False, dinamico=True, nome='Pomar')
    pacote('Pomar-Serra', 'paisagem', nome='Serra', ordem=2)
    pacote('Pomar-Lago', 'paisagem', nome='Lago', ordem=1)
    pacote('Pomar-Onda', 'abstrato', nome='Onda')
    fotos = BASE / 'fotos'
    for n in ('c.jpg', 'a.jpg', 'b.png', '.oculta.jpg', 'texto.txt'):
        jpg(fotos / n)
    os.environ.pop('MACBOOK_FUNDO_AGORA', None)
    os.environ.pop('MACBOOK_FUNDO_TELAS', None)
    return fotos


def cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        r = f.main(list(args))
    return r, out.getvalue(), err.getvalue()


def cfg():
    return json.loads((CASA / '.config/macbook-fundo.json').read_text())


def est():
    return json.loads((CASA / '.local/state/macbook-fundo.json').read_text())


def scripts():
    return [s for s in PLASMA.read_text().split('\n//--\n') if s.strip() and 'screenGeometry' not in s] \
        if PLASMA.exists() else []


def bloqueio():
    return (CASA / '.config/kscreenlockerrc').read_text()


def utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


# ---------------------------------------------------------------- sol
@caso
def elevacao_do_sol_confere_com_valores_conhecidos():
    # equinócio, meio-dia solar em Greenwich, no equador: sol quase a pino
    assert abs(f.elevacao_sol(0, 0, utc('2026-03-20T12:07')) - 90) < 2
    # São Paulo, solstício de inverno, 12h locais (15h UTC): 90 - 23,5 - 23,4 ≈ 43°
    assert abs(f.elevacao_sol(-23.55, -46.63, utc('2026-06-21T15:00')) - 43) < 2
    # meia-noite em São Paulo: bem abaixo do horizonte
    assert f.elevacao_sol(-23.55, -46.63, utc('2026-06-21T03:00')) < -40
    # Oslo no verão, meia-noite: sol perto do horizonte, mas abaixo
    e = f.elevacao_sol(59.9, 10.75, utc('2026-06-21T23:15'))
    assert -10 < e < 0, e
    # manhã sobe, tarde desce
    assert f.sol_subindo(-23.55, -46.63, utc('2026-06-21T11:00'))
    assert not f.sol_subindo(-23.55, -46.63, utc('2026-06-21T19:00'))


def quadros():
    return [{'arquivo': f'dinamico/{n}.jpg', 'hora': h, 'sol': s, 'fase': fa, 'escuro': e}
            for n, h, s, fa, e in QUADROS]


@caso
def quadro_pela_altura_do_sol():
    q = quadros()
    assert f.quadro_pelo_sol(q, -30, True) == 7      # madrugada: ainda a noite
    assert f.quadro_pelo_sol(q, -8, True) == 0
    assert f.quadro_pelo_sol(q, -1, True) == 1
    assert f.quadro_pelo_sol(q, 5, True) == 2
    assert f.quadro_pelo_sol(q, 30, True) == 3
    assert f.quadro_pelo_sol(q, 60, True) == 4
    assert f.quadro_pelo_sol(q, 50, False) == 4     # começo da tarde, acima de todos os limites da tarde
    assert f.quadro_pelo_sol(q, 37, False) == 4     # 16h no verão: o do meio-dia continua até o sol baixar a 20°
    assert f.quadro_pelo_sol(q, 37, False, maxima=88) == 4
    assert f.quadro_pelo_sol(q, 10, False) == 5
    assert f.quadro_pelo_sol(q, -3, False) == 6
    assert f.quadro_pelo_sol(q, -20, False) == 7
    # sol que nunca chega a 45°: o quadro do meio-dia aparece mesmo assim
    assert f.quadro_pelo_sol(q, 42, True, maxima=43) == 4
    assert f.quadro_pelo_sol(q, 42, True) == 3
    assert abs(f.altura_maxima_sol(-23.55, utc('2026-06-21T15:00')) - 43) < 1


@caso
def quadro_em_datas_latitudes_e_horas():
    q = quadros()
    sp = {'lat': -23.55, 'lon': -46.63}
    i = lambda lug, s: f.escolher_quadro(q, lug, utc(s))
    assert i(sp, '2026-06-21T15:00') == (4, 'sol')    # meio-dia
    assert i(sp, '2026-06-21T05:00')[0] == 7          # 2h da madrugada
    assert i(sp, '2026-06-21T21:00')[0] in (6, 7)     # 18h no inverno: crepúsculo/noite
    assert i(sp, '2026-12-21T21:00')[0] in (5, 6)     # 18h no verão: ainda sol baixo
    # Oslo no inverno: o sol nunca passa de ~7°; os limites de dia encolhem na mesma proporção
    assert i(oslo := {'lat': 59.9, 'lon': 10.75}, '2026-12-21T08:00')[0] in (0, 1, 7)
    assert i(oslo, '2026-12-21T14:30')[0] in (5, 6)
    oslo = {'lat': 59.9, 'lon': 10.75}
    assert i(oslo, '2026-12-21T11:30')[0] == 4      # o quadro do meio-dia, com o sol a ~7°
    # Tromsø, noite polar: sol sempre abaixo de 0 → nunca um quadro de dia
    tromso = {'lat': 69.65, 'lon': 18.96}
    for h in range(0, 24, 3):
        assert i(tromso, f'2026-12-21T{h:02d}:00')[0] in (0, 1, 6, 7), h
    # sol da meia-noite: sempre de dia
    for h in range(0, 24, 3):
        assert i(tromso, f'2026-06-21T{h:02d}:00')[0] in (2, 3, 4, 5), h


@caso
def quadro_pela_hora_sem_lugar():
    q = quadros()
    os.environ['MACBOOK_FUNDO_FUSO'] = 'America/Sao_Paulo'
    # 14h locais = 17h UTC
    assert f.escolher_quadro(q, None, utc('2026-06-21T17:00')) == (4, 'hora')
    assert f.escolher_quadro(q, None, utc('2026-06-21T06:00'))[0] == 7    # 3h: a noite de ontem
    assert f.escolher_quadro(q, None, utc('2026-06-21T09:10'))[0] == 1    # 6h10
    assert f.escolher_quadro(q, None, utc('2026-06-22T02:00'))[0] == 7    # 23h


@caso
def proxima_troca_do_quadro():
    q = quadros()
    s = f.proxima_troca_quadro(q, None, utc('2026-06-21T17:00'))           # 14h → 15h
    assert s == 60 * 60, s
    sp = {'lat': -23.55, 'lon': -46.63}
    s = f.proxima_troca_quadro(q, sp, utc('2026-06-21T15:00'))
    assert 60 < s < 6 * 3600, s


@caso
def lugar_pelo_clima_pelo_fuso_e_manual():
    montar()
    (BASE / 'zonas.tab').write_text('# x\nBR\t-2332-04637\tAmerica/Sao_Paulo\tBrazil (southeast)\n'
                                    'NO\t+5955+01045\tEurope/Oslo\n')
    os.environ['MACBOOK_FUNDO_ZONAS'] = str(BASE / 'zonas.tab')
    l = f.lugar({})
    assert l['fonte'] == 'fuso' and abs(l['lat'] + 23.53) < 0.01 and abs(l['lon'] + 46.62) < 0.01, l
    os.environ['MACBOOK_FUNDO_FUSO'] = 'Europe/Oslo'
    assert abs(f.lugar({})['lat'] - 59.92) < 0.01
    os.environ['MACBOOK_FUNDO_FUSO'] = 'Etc/Desconhecido'
    assert f.lugar({}) is None
    os.environ['MACBOOK_FUNDO_FUSO'] = 'America/Sao_Paulo'
    (BASE / 'notif.json').write_text(json.dumps({'clima_local': {'nome': 'Recife', 'lat': -8.05, 'lon': -34.9}}))
    assert f.lugar({})['nome'] == 'Recife' and f.lugar({})['fonte'] == 'clima'
    assert f.lugar({'local': {'lat': 1, 'lon': 2, 'nome': 'X'}})['fonte'] == 'ajustes'
    r, _, _ = cli('local', '10', '20', 'Algum Lugar')
    assert r == 0 and cfg()['local'] == {'lat': 10.0, 'lon': 20.0, 'nome': 'Algum Lugar'}
    assert cli('local', '100', '0')[0] == 2
    cli('local', 'auto')
    assert cfg()['local'] is None


# ---------------------------------------------------------------- pacotes e catálogo
@caso
def lista_pacotes_categorias_e_cores():
    montar()
    ps = f.pacotes()
    assert set(ps) == {'MacTahoe', 'MacTahoe-Light', 'MacTahoe-Dark', 'Pomar-Pomar', 'Pomar-Serra', 'Pomar-Lago',
                       'Pomar-Onda'}
    assert ps['Pomar-Pomar']['categoria'] == 'dinamico' and len(ps['Pomar-Pomar']['quadros']) == 8
    assert ps['MacTahoe']['categoria'] == 'abstrato'     # ondas azuis: não é paisagem
    assert f.melhor_imagem(ps['Pomar-Lago']['claras']).endswith('2880x1800.jpg')
    c = f.catalogo()
    nomes = [s['id'] for s in c['secoes']]
    assert nomes == ['dinamico', 'paisagem', 'abstrato'], nomes
    pais = next(s for s in c['secoes'] if s['id'] == 'paisagem')
    assert [i['id'] for i in pais['itens']][:2] == ['Pomar-Lago', 'Pomar-Serra']   # pela ordem do X-Pomar
    assert not {'MacTahoe', 'MacTahoe-Light', 'MacTahoe-Dark'} & {i['id'] for i in pais['itens']}
    # "Alternar Paisagens" gira só pelas fotos: nem o MacTahoe nem as variantes dele (o fundo azul do defeito)
    itens = f.itens_da_escolha({'tipo': 'categoria', 'categoria': 'paisagem'}, ps)
    assert itens and not any(i.startswith('MacTahoe') for i in itens), itens
    abst = f.itens_da_escolha({'tipo': 'categoria', 'categoria': 'abstrato'}, ps)
    assert 'MacTahoe' in abst and 'MacTahoe-Light' not in abst and 'MacTahoe-Dark' not in abst, abst
    assert 10 <= len(c['cores']) <= 12 and all(len(x['cor']) == 7 for x in c['cores'])
    assert [a['valor'] for a in c['ajustes']] == ['preencher', 'ajustar', 'esticar', 'centralizar', 'lado-a-lado']
    r, out, _ = cli('listar')
    assert r == 0 and 'Pomar-Pomar' in out and 'dinâmico' in out
    r, out, _ = cli('listar', '--json')
    assert json.loads(out)['secoes'][0]['itens'][0]['dinamico'] is True
    # pacote do usuário tem precedência; pacote quebrado é ignorado
    (PAC / 'Quebrado').mkdir()
    (PAC / 'Quebrado/metadata.json').write_text('{}')
    assert 'Quebrado' not in f.pacotes()


# ---------------------------------------------------------------- padrão, migração e marca
@caso
def padrao_e_mactahoe_automatico():
    montar()
    c = f.ler_config()
    assert c['principal'] == {'tipo': 'pacote', 'id': 'MacTahoe', 'aparencia': 'automatico'}
    assert c['todas_as_telas'] is True
    f.atualizar('login', modo='claro')
    d = est()['telas']['todas']['desenho']
    assert d['imagem'] == str(PAC / 'MacTahoe/contents/images/2880x1800.jpg'), d
    f.atualizar('aparencia', modo='escuro')
    d = est()['telas']['todas']['desenho']
    assert d['imagem'] == str(PAC / 'MacTahoe/contents/images_dark/2880x1800.jpg'), d


@caso
def marca_escolhe_o_padrao():
    montar()
    (BASE / 'marca').mkdir()
    (BASE / 'marca/nomes').write_text('pacote=teste\nfundo.padrao=Pomar-Pomar\n')
    sys.modules.pop('marca', None)
    try:
        c = f.config_padrao()
        assert c['principal'] == {'tipo': 'pacote', 'id': 'Pomar-Pomar', 'aparencia': 'dinamico'}, c
        (BASE / 'marca/nomes').write_text('pacote=teste\nfundo.padrao=NaoExiste\n')
        import marca
        marca.limpar_cache()
        assert f.config_padrao()['principal']['id'] == 'MacTahoe'
    finally:
        shutil.rmtree(BASE / 'marca', ignore_errors=True)
        if 'marca' in sys.modules:
            sys.modules['marca'].limpar_cache()


@caso
def migra_o_arquivo_antigo():
    fotos = montar()
    (CASA / '.config/macbook-fundo').write_text(str(fotos / 'a.jpg') + '\n')
    c = f.ler_config()
    assert c['principal'] == {'tipo': 'arquivo', 'caminho': str(fotos / 'a.jpg'), 'ajuste': 'preencher'}
    assert not (CASA / '.config/macbook-fundo').exists()
    assert (CASA / '.config/macbook-fundo.migrado').exists()
    assert cfg()['principal']['caminho'] == str(fotos / 'a.jpg')
    # arquivo antigo apontando para imagem que não existe mais: fica o padrão
    montar()
    (CASA / '.config/macbook-fundo').write_text('/nao/existe.jpg')
    assert f.ler_config()['principal']['id'] == 'MacTahoe'


# ---------------------------------------------------------------- linha de comando e aparência
@caso
def aplicar_pacote_com_cada_aparencia():
    montar()
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T12:00'       # meio-dia em São Paulo
    (BASE / 'notif.json').write_text(json.dumps({'clima_local': {'nome': 'SP', 'lat': -23.55, 'lon': -46.63}}))
    r, _, err = cli('aplicar', 'Pomar-Pomar')
    assert r == 0, err
    assert cfg()['principal'] == {'tipo': 'pacote', 'id': 'Pomar-Pomar', 'aparencia': 'dinamico'}
    d = est()['telas']['todas']['desenho']
    assert d['imagem'].endswith('dinamico/04.jpg') and d['quadro'] == 4 and d['como'] == 'sol', d
    assert 'dinamico/04.jpg' in scripts()[-1] and "wallpaperPlugin='org.kde.image'" in scripts()[-1]
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T23:30'
    f.atualizar('tempo')
    assert est()['telas']['todas']['desenho']['imagem'].endswith('dinamico/07.jpg')
    # escuro estático, sem images_dark: o quadro escuro da noite
    assert cli('opcoes', '--aparencia', 'escuro')[0] == 0
    assert est()['telas']['todas']['desenho']['imagem'].endswith('dinamico/07.jpg')
    assert cli('opcoes', '--aparencia', 'claro')[0] == 0
    assert est()['telas']['todas']['desenho']['imagem'].endswith('images/2880x1800.jpg')
    # automático segue o Modo Escuro do sistema (~/.config/macbook-aparencia)
    cli('aplicar', 'Pomar-Serra', '--aparencia', 'automatico')
    assert '/images/' in est()['telas']['todas']['desenho']['imagem']
    (CASA / '.config/macbook-aparencia').write_text('escuro\n')
    f.atualizar('aparencia')
    assert '/images_dark/' in est()['telas']['todas']['desenho']['imagem']
    # dinâmico num pacote que não é dinâmico: erro claro
    r, _, err = cli('opcoes', '--aparencia', 'dinamico')
    assert r == 2 and 'não é dinâmico' in err
    # MacTahoe-Light, sem images_dark, mas com irmão -Dark
    cli('aplicar', 'MacTahoe-Light', '--aparencia', 'escuro')
    assert 'MacTahoe-Dark/contents/images' in est()['telas']['todas']['desenho']['imagem']


@caso
def fundo_que_sumiu_volta_ao_padrao():
    fotos = montar()
    cli('aplicar', str(fotos / 'c.jpg'))
    (fotos / 'c.jpg').unlink()
    f.atualizar('tempo', modo='claro')
    assert est()['telas']['todas']['desenho']['pacote'] == 'MacTahoe'
    cli('aplicar', 'Pomar-Onda')
    shutil.rmtree(PAC / 'Pomar-Onda')
    f.atualizar('tempo', modo='claro')
    assert est()['telas']['todas']['desenho']['pacote'] == 'MacTahoe'
    assert cfg()['principal']['id'] == 'Pomar-Onda'        # a escolha fica: se o pacote voltar, volta


@caso
def so_troca_quando_muda():
    montar()
    cli('aplicar', 'Pomar-Lago')
    n = len(scripts())
    f.atualizar('tempo')
    f.atualizar('tempo')
    assert len(scripts()) == n, 'não deveria repintar a mesa sem mudança'
    f.atualizar('tempo', forcar=True)
    assert len(scripts()) == n + 1


@caso
def cores_e_cor_personalizada():
    montar()
    r, _, _ = cli('aplicar', 'cor:#1D4F91')
    assert r == 0 and cfg()['principal'] == {'tipo': 'cor', 'cor': '#1d4f91'}
    s = scripts()[-1]
    assert "wallpaperPlugin='org.kde.color'" in s and '"#1d4f91"' in s
    assert est()['telas']['todas']['nome'] == 'Azul'
    assert cfg()['cores'] == []                          # da paleta: não vira personalizada
    cli('aplicar', 'cor:#abc')
    assert cfg()['principal']['cor'] == '#aabbcc' and cfg()['cores'] == ['#aabbcc']
    assert est()['telas']['todas']['nome'] == 'Cor personalizada'
    b = bloqueio()
    assert 'WallpaperPlugin=org.kde.color' in b and '[Greeter][Wallpaper][org.kde.color][General]\nColor=#aabbcc' in b
    r, _, err = cli('aplicar', 'cor:azul')
    assert r == 2 and 'cor inválida' in err


@caso
def ajustes_mapeados_para_o_fillmode():
    fotos = montar()
    esperado = {'preencher': 2, 'ajustar': 1, 'esticar': 0, 'centralizar': 6, 'lado-a-lado': 3}
    assert f.AJUSTES == esperado
    for nome, n in esperado.items():
        r, _, err = cli('aplicar', str(fotos / 'a.jpg'), '--ajuste', nome, '--cor-lateral', '#102030')
        assert r == 0, err
        s = scripts()[-1]
        assert f"writeConfig('FillMode',{n})" in s and '"#102030"' in s, s
        assert f'FillMode={n}' in bloqueio()
    assert cli('aplicar', str(fotos / 'a.jpg'), '--ajuste', 'torto')[0] == 2
    # aparência não faz sentido numa foto
    assert cli('aplicar', str(fotos / 'a.jpg'), '--aparencia', 'escuro')[0] == 2
    # caminhos com aspas e espaços viram texto JSON válido no script
    estranho = fotos / 'meu "fundo" 1.jpg'
    jpg(estranho)
    cli('aplicar', str(estranho))
    assert json.dumps('file://' + str(estranho)) in scripts()[-1]
    # file:// do app Arquivos e do Fotos
    from urllib.parse import quote
    assert cli('aplicar', 'file://' + quote(str(fotos / 'b.png')))[0] == 0
    assert cfg()['principal']['caminho'] == str(fotos / 'b.png')


@caso
def tela_de_bloqueio_acompanha_a_mesa():
    fotos = montar()
    (CASA / '.config/kscreenlockerrc').write_text('[$Version]\nupdate_info=x\n\n[Daemon]\nAutolock=false\n\n'
                                                  '[Greeter][Wallpaper][org.kde.image][General]\nImage=file:///velho.jpg\n')
    cli('aplicar', str(fotos / 'c.jpg'), '--ajuste', 'ajustar')
    b = bloqueio()
    assert 'Autolock=false' in b and 'update_info=x' in b, b
    assert f'Image=file://{fotos}/c.jpg' in b and 'velho' not in b and 'FillMode=1' in b
    assert b.count('[Greeter][Wallpaper][org.kde.image][General]') == 1
    assert '[Greeter]\nWallpaperPlugin=org.kde.image' in b
    assert f.kconfig_ler(str(CASA / '.config/kscreenlockerrc'), ('Daemon',), 'Autolock') == 'false'
    # gravar de novo o mesmo: o arquivo não muda
    m = (CASA / '.config/kscreenlockerrc').stat().st_mtime_ns
    assert f.gravar_bloqueio(est()['telas']['todas']['desenho']) is False
    assert (CASA / '.config/kscreenlockerrc').stat().st_mtime_ns == m


# ---------------------------------------------------------------- pastas e troca de imagem
@caso
def pasta_em_ordem_e_troca_por_tempo():
    fotos = montar()
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T10:00:00'
    r, _, err = cli('aplicar', f'pasta:{fotos}', '--trocar', '300', '--ajuste', 'centralizar')
    assert r == 0, err
    c = cfg()
    assert c['principal']['tipo'] == 'pasta' and c['principal']['trocar'] == 300 and str(fotos) in c['pastas']
    assert est()['telas']['todas']['atual'] == str(fotos / 'a.jpg')           # imagens em ordem, sem ocultas
    assert f.imagens_da_pasta(str(fotos)) == [str(fotos / x) for x in ('a.jpg', 'b.png', 'c.jpg')]
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T10:04:00'
    espera, _ = f.atualizar('tempo')
    assert est()['telas']['todas']['atual'].endswith('a.jpg') and 50 < espera <= 60, espera
    seq = []
    for minuto in (5, 10, 15, 20):
        os.environ['MACBOOK_FUNDO_AGORA'] = f'2026-06-21T10:{minuto:02d}:00'
        f.atualizar('tempo')
        seq.append(os.path.basename(est()['telas']['todas']['atual']))
    assert seq == ['b.png', 'c.jpg', 'a.jpg', 'b.png'], seq
    assert "writeConfig('FillMode',6)" in scripts()[-1]
    # uma imagem some: segue para a próxima em ordem alfabética
    (fotos / 'b.png').unlink()
    f.atualizar('tempo')
    assert est()['telas']['todas']['atual'].endswith('c.jpg')


@caso
def troca_ao_iniciar_ao_despertar_e_diaria():
    fotos = montar()
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T10:00:00'
    cli('aplicar', str(fotos), '--trocar', 'login')
    assert est()['telas']['todas']['atual'].endswith('a.jpg')
    f.atualizar('tempo')
    f.atualizar('despertar')
    assert est()['telas']['todas']['atual'].endswith('a.jpg')
    f.atualizar('login')
    assert est()['telas']['todas']['atual'].endswith('b.png')
    cli('opcoes', '--trocar', 'despertar')
    f.atualizar('login')
    assert est()['telas']['todas']['atual'].endswith('b.png')
    f.atualizar('despertar')
    assert est()['telas']['todas']['atual'].endswith('c.jpg')
    cli('opcoes', '--trocar', 'diario')
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T23:59:00'
    espera, _ = f.atualizar('tempo')
    assert est()['telas']['todas']['atual'].endswith('c.jpg') and espera <= 62, espera
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-22T00:00:30'
    f.atualizar('tempo')
    assert est()['telas']['todas']['atual'].endswith('a.jpg')
    assert cli('opcoes', '--trocar', '2')[0] == 2                              # menos de 5 s: recusado
    assert cli('aplicar', 'Pomar-Lago', '--trocar', '60')[0] == 2              # pacote único não troca


@caso
def ordem_aleatoria_sem_repetir_na_volta():
    fotos = montar()
    for i in range(10):
        jpg(fotos / f'x{i}.jpg')
    itens = f.imagens_da_pasta(str(fotos))
    rnd = random.Random(7)
    e = {}
    vistos = [f.avancar(e, itens, True, rnd) for _ in range(len(itens))]
    assert sorted(vistos) == sorted(itens), 'uma volta passa por todas, sem repetir'
    assert vistos != itens, 'embaralhada'
    seguinte = f.avancar(e, itens, True, rnd)
    assert seguinte != vistos[-1], 'nova volta não começa pela mesma imagem'
    # pela linha de comando
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T10:00:00'
    r, _, err = cli('aplicar', str(fotos), '--trocar', '5', '--aleatorio')
    assert r == 0, err
    assert cfg()['principal']['aleatorio'] is True and len(est()['telas']['todas']['ordem']) == len(itens)
    cli('opcoes', '--sem-aleatorio')
    assert cfg()['principal']['aleatorio'] is False


@caso
def categoria_troca_entre_os_pacotes():
    montar()
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T10:00:00'
    r, _, err = cli('aplicar', 'categoria:paisagem', '--trocar', '60', '--sem-aleatorio', '--aparencia', 'claro')
    assert r == 0, err
    assert est()['telas']['todas']['atual'] == 'Pomar-Lago', est()['telas']['todas']['atual']
    vistos = set()
    for m in range(1, 6):
        os.environ['MACBOOK_FUNDO_AGORA'] = f'2026-06-21T10:{m:02d}:00'
        f.atualizar('tempo')
        vistos.add(est()['telas']['todas']['atual'])
    assert {'Pomar-Lago', 'Pomar-Serra'} <= vistos, vistos
    assert est()['telas']['todas']['nome'] == 'Paisagens'
    assert cli('aplicar', 'categoria:nada')[0] == 2


# ---------------------------------------------------------------- várias telas
@caso
def varias_telas():
    fotos = montar()
    os.environ['MACBOOK_FUNDO_TELAS'] = '1680x1050,1920x1080'
    assert [t['largura'] for t in f.telas()] == [1680, 1920]
    cli('aplicar', 'Pomar-Lago')
    assert 'd.screen!=' not in scripts()[-1]                                    # todas as telas
    assert cli('todas-as-telas', 'nao')[0] == 0
    cli('aplicar', str(fotos / 'c.jpg'), '--tela', '1')
    c = cfg()
    assert c['todas_as_telas'] is False and c['por_tela']['1']['caminho'] == str(fotos / 'c.jpg')
    assert c['principal']['id'] == 'Pomar-Lago'
    ss = scripts()
    assert any('if(d.screen!=1)continue;' in s and 'c.jpg' in s for s in ss)
    assert any('if(d.screen!=0)continue;' in s and 'Pomar-Lago' in s for s in ss)
    assert 'Pomar-Lago' in bloqueio()                                           # bloqueio: a tela principal
    r, out, _ = cli('estado', '--json')
    e = json.loads(out)
    assert set(e['por_tela']) == {'0', '1'} and len(e['telas']) == 2
    cli('todas-as-telas', 'sim')
    assert 'tela1' not in est()['telas'] and 'd.screen!=' not in scripts()[-1]


# ---------------------------------------------------------------- pastas do usuário e estado
@caso
def adicionar_e_remover_pasta():
    fotos = montar()
    (CASA / 'Imagens').mkdir()
    jpg(CASA / 'Imagens/foto.jpg')
    c = f.ler_config()
    assert c['pastas'] == [str(CASA / 'Imagens')]                             # Imagens vem de início
    assert cli('pasta-adicionar', str(fotos))[0] == 0
    assert cfg()['pastas'] == [str(CASA / 'Imagens'), str(fotos)]
    cat = f.catalogo()
    p = next(x for x in cat['pastas'] if x['caminho'] == str(fotos))
    assert p['total'] == 3 and p['nome'] == 'fotos'
    cli('pasta-adicionar', str(fotos))
    assert cfg()['pastas'].count(str(fotos)) == 1
    cli('pasta-remover', str(fotos))
    assert cfg()['pastas'] == [str(CASA / 'Imagens')]
    assert cli('pasta-adicionar', '/nao/existe')[0] == 2


@caso
def estado_padrao_e_ajuda():
    montar()
    r, out, _ = cli('estado')
    assert r == 0 and 'Tela 0' in out and 'Todas as telas: sim' in out
    cli('aplicar', 'cor:#1d1d1f')
    r, _, _ = cli('padrao')
    assert r == 0 and cfg()['principal']['id'] == 'MacTahoe'
    assert cli('desconhecido')[0] == 1
    assert cli('aplicar', '/nao/existe.jpg')[0] == 2
    r, out, _ = cli('quadro', 'Pomar-Pomar', '--json')
    assert r == 0 and 'quadro' in json.loads(out)
    assert cli('quadro', 'Pomar-Lago')[0] == 2
    assert cli()[0] == 1


@caso
def plasma_falso_nunca_chama_o_de_verdade():
    montar()
    chamou = []
    real = f.subprocess.run
    f.subprocess.run = lambda *a, **k: chamou.append(a) or real(['true'])
    try:
        cli('aplicar', 'Pomar-Onda')
    finally:
        f.subprocess.run = real
    assert not chamou, chamou


@caso
def kconfig_novo_e_grupos_aninhados():
    montar()
    arq = str(BASE / 'k.rc')
    assert f.kconfig_gravar(arq, {('A', 'B'): {'x': '1'}, ('A',): {'y': '2'}})
    t = open(arq).read()
    assert '[A][B]\nx=1' in t and '[A]\ny=2' in t
    f.kconfig_gravar(arq, {('A', 'B'): {'x': '3', 'z': '4'}})
    t = open(arq).read()
    assert '[A][B]\nx=3\nz=4' in t and t.count('[A][B]') == 1


@caso
def servico_troca_sozinho_e_relê_a_config():
    import subprocess
    import time
    fotos = montar()
    amb = {**os.environ, 'DBUS_SESSION_BUS_ADDRESS': 'unix:path=/nao/existe'}
    amb.pop('MACBOOK_FUNDO_AGORA', None)
    cli('aplicar', str(fotos), '--trocar', '5')
    assert est()['telas']['todas']['atual'].endswith('a.jpg')
    p = subprocess.Popen([sys.executable, str(MOD), 'vigiar'], env=amb, stdout=subprocess.DEVNULL,
                         stderr=subprocess.PIPE, text=True)
    try:
        pid = BASE / 'run' / f'macbook-fundo-{os.getuid()}.pid'
        for _ in range(50):
            if pid.exists():
                break
            time.sleep(0.1)
        assert pid.read_text().strip() == str(p.pid)
        time.sleep(6.5)
        assert est()['telas']['todas']['atual'].endswith('b.png'), est()['telas']['todas']
        # mudar pela linha de comando avisa o serviço (SIGUSR1); ele continua vivo
        n = len(scripts())
        assert f.avisar_servico() is True
        os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T10:00'
        assert f.avisar_servico() is False             # hora fingida: o serviço não é chamado
        os.environ.pop('MACBOOK_FUNDO_AGORA')
        time.sleep(0.5)
        assert p.poll() is None
        cli('aplicar', 'cor:#1d1d1f')
        time.sleep(0.5)
        assert p.poll() is None and est()['telas']['todas']['nome'] == 'Grafite'
        assert len(scripts()) >= n + 1
    finally:
        p.terminate()
        p.wait(5)
    assert not pid.exists()


# ---------------------------------------------------------------- persistência: a última escolha vale, venha de onde vier
def mesa_ligar(modo='claro', telas=1):
    """Liga o Plasma falso que guarda o que está na mesa (como o appletsrc de verdade)."""
    os.environ['MACBOOK_FUNDO_MESA'] = str(MESA)
    MESA.write_text(json.dumps({str(i): {'plugin': 'org.kde.image', 'valor': '', 'ajuste': ''} for i in range(telas)}))
    (CASA / '.config/macbook-aparencia').write_text(modo)


def plasma_escolhe(valor, plugin='org.kde.image', tela=0, ajuste='2'):
    """Alguém escolhe o fundo por fora do macbook-fundo (diálogo do Plasma, plasma-apply-wallpaperimage)."""
    m = json.loads(MESA.read_text())
    m[str(tela)] = {'plugin': plugin, 'valor': valor, 'ajuste': ajuste}
    MESA.write_text(json.dumps(m))


def na_mesa(tela=0):
    return json.loads(MESA.read_text())[str(tela)]['valor']


def trocar_modo(m):
    """Como o macbook-aparencia faz: grava o modo e pede ao macbook-fundo para refazer."""
    (CASA / '.config/macbook-aparencia').write_text(m)
    assert cli('atualizar', '--motivo', 'aparencia', '--modo', m)[0] == 0


@caso
def escolha_no_plasma_sobrevive_ao_reinicio_e_ao_claro_escuro():
    fotos = montar()
    mesa_ligar('claro')
    cli('aplicar', 'MacTahoe')
    assert na_mesa().endswith('MacTahoe/contents/images/2880x1800.jpg'), na_mesa()
    plasma_escolhe('file://' + str(fotos / 'a.jpg'), ajuste='1')
    f.atualizar('login')                               # reinício: o serviço sobe com a sessão
    assert cfg()['principal'] == {'tipo': 'arquivo', 'caminho': str(fotos / 'a.jpg'), 'ajuste': 'ajustar'}, cfg()
    assert na_mesa() == 'file://' + str(fotos / 'a.jpg')
    assert str(fotos / 'a.jpg') in bloqueio()          # a tela de bloqueio acompanha
    assert est()['adotado']['escolha']['tipo'] == 'arquivo'
    for m in ('escuro', 'claro', 'escuro'):
        trocar_modo(m)
        assert na_mesa() == 'file://' + str(fotos / 'a.jpg'), (m, na_mesa())
    # nome com espaço (o Plasma grava %20)
    jpg(fotos / 'minha foto.jpg')
    plasma_escolhe('file://' + str(fotos / 'minha%20foto.jpg'))
    f.atualizar('login')
    assert cfg()['principal']['caminho'] == str(fotos / 'minha foto.jpg'), cfg()


@caso
def variantes_do_mactahoe_e_pacote_inteiro_pelo_plasma():
    montar()
    mesa_ligar('escuro')
    cli('aplicar', 'Pomar-Serra')
    # no modo escuro, a imagem do MacTahoe-Dark = MacTahoe no Automático (o caso do MacBook)
    plasma_escolhe('file://' + str(PAC / 'MacTahoe-Dark/contents/images/2880x1800.jpg'))
    f.atualizar('login')
    assert cfg()['principal'] == {'tipo': 'pacote', 'id': 'MacTahoe', 'aparencia': 'automatico'}, cfg()
    trocar_modo('claro')
    assert '/MacTahoe/contents/images/' in na_mesa(), na_mesa()
    # no modo claro, escolher a escura fixa o Escuro: trocar de modo não a desfaz
    plasma_escolhe('file://' + str(PAC / 'MacTahoe-Dark/contents/images/2880x1800.jpg'))
    f.atualizar('tempo')
    assert cfg()['principal'] == {'tipo': 'pacote', 'id': 'MacTahoe', 'aparencia': 'escuro'}, cfg()
    for m in ('escuro', 'claro'):
        trocar_modo(m)
        assert 'images_dark' in na_mesa() or 'MacTahoe-Dark' in na_mesa(), (m, na_mesa())
    # o diálogo do Plasma grava a pasta do pacote
    plasma_escolhe(str(PAC / 'Pomar-Lago') + '/')
    f.atualizar('tempo')
    assert cfg()['principal'] == {'tipo': 'pacote', 'id': 'Pomar-Lago', 'aparencia': 'automatico'}, cfg()
    assert 'Pomar-Lago/contents/images/' in na_mesa()


@caso
def cor_e_outros_plugins_do_plasma():
    montar()
    mesa_ligar('claro')
    cli('aplicar', 'Pomar-Serra')
    plasma_escolhe('29,79,145', plugin='org.kde.color')
    f.atualizar('login')
    assert cfg()['principal'] == {'tipo': 'cor', 'cor': '#1d4f91'}, cfg()
    assert 'org.kde.color' in bloqueio()
    # apresentação de slides do Plasma: o macbook-fundo não pinta por cima, nem ao trocar de modo
    plasma_escolhe('', plugin='org.kde.slideshow')
    f.atualizar('tempo')
    assert cfg()['principal'] == {'tipo': 'plasma', 'plugin': 'org.kde.slideshow'}, cfg()
    trocar_modo('escuro')
    f.atualizar('login')
    assert json.loads(MESA.read_text())['0']['plugin'] == 'org.kde.slideshow'
    r, out, _ = cli('estado')
    assert r == 0 and 'plasma' in out, out
    # e escolher de novo nos Ajustes volta a valer
    cli('aplicar', 'Pomar-Onda')
    assert 'Pomar-Onda' in na_mesa() and cfg()['principal']['id'] == 'Pomar-Onda'


@caso
def pintado_por_cima_sem_ser_escolha_volta_ao_escolhido():
    """O macbook-layout antigo (e as instalações) pintavam o MacTahoe direto no Plasma; o estado dizia que estava
    tudo certo e o fundo escolhido sumia. Sem registro do que estava na mesa, a escolha gravada manda."""
    montar()
    mesa_ligar('escuro', telas=2)
    cli('aplicar', 'Pomar-Serra')
    e = est()
    e.pop('mesa')                                      # estado da versão antiga
    (CASA / '.local/state/macbook-fundo.json').write_text(json.dumps(e))
    plasma_escolhe('file://' + str(PAC / 'MacTahoe-Dark/contents/images/2880x1800.jpg'))
    f.atualizar('login')
    assert cfg()['principal']['id'] == 'Pomar-Serra', cfg()
    assert 'Pomar-Serra' in na_mesa() and 'Pomar-Serra' in na_mesa(1)
    # tela nova (monitor ligado) com o fundo padrão do Plasma: recebe o escolhido, sem virar escolha
    m = json.loads(MESA.read_text())
    m['2'] = {'plugin': 'org.kde.image', 'valor': '', 'ajuste': ''}
    MESA.write_text(json.dumps(m))
    f.atualizar('tempo')
    assert cfg()['principal']['id'] == 'Pomar-Serra' and 'Pomar-Serra' in na_mesa(2)


@caso
def dinamico_e_pasta_nao_pintam_por_cima_da_escolha_no_plasma():
    fotos = montar()
    mesa_ligar('claro')
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T10:00'
    cli('aplicar', 'Pomar-Pomar')
    antes = na_mesa()
    plasma_escolhe('file://' + str(fotos / 'c.jpg'))
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T21:00'   # outro quadro
    f.atualizar('tempo')
    assert na_mesa() == 'file://' + str(fotos / 'c.jpg') != antes and cfg()['principal']['tipo'] == 'arquivo'
    # pasta com troca a cada 5 s: a escolha no Plasma também vence a troca
    cli('aplicar', str(fotos), '--trocar', '5')
    plasma_escolhe('file://' + str(PAC / 'Pomar-Onda/contents/images/2880x1800.jpg'))
    os.environ['MACBOOK_FUNDO_AGORA'] = '2026-06-21T21:10'
    f.atualizar('tempo')
    assert cfg()['principal'] == {'tipo': 'pacote', 'id': 'Pomar-Onda', 'aparencia': 'automatico'}, cfg()
    assert 'Pomar-Onda' in na_mesa()


@caso
def nossa_propria_pintura_nao_vira_escolha_e_a_ultima_vence():
    fotos = montar()
    mesa_ligar('claro')
    cli('aplicar', 'MacTahoe')
    trocar_modo('escuro')                              # o Automático troca a variante...
    assert 'images_dark' in na_mesa()
    assert cfg()['principal'] == {'tipo': 'pacote', 'id': 'MacTahoe', 'aparencia': 'automatico'}   # ...sem virar escolha
    assert 'adotado' not in est()
    # Plasma → Ajustes → Plasma: sempre a última
    plasma_escolhe('file://' + str(fotos / 'a.jpg'))
    cli('aplicar', 'Pomar-Lago')
    assert cfg()['principal']['id'] == 'Pomar-Lago' and 'Pomar-Lago' in na_mesa()
    plasma_escolhe('file://' + str(fotos / 'c.jpg'))
    r, out, _ = cli('estado', '--json')                # abrir os Ajustes já mostra a escolha feita por fora
    assert json.loads(out)['por_tela']['0']['escolha']['caminho'] == str(fotos / 'c.jpg'), out
    f.atualizar('login')
    assert cfg()['principal']['caminho'] == str(fotos / 'c.jpg') and na_mesa().endswith('c.jpg')
    # foto que sumiu depois de escolhida no Plasma: o padrão aparece, a escolha fica gravada
    (fotos / 'c.jpg').unlink()
    f.atualizar('login')
    assert cfg()['principal']['caminho'] == str(fotos / 'c.jpg') and 'MacTahoe' in na_mesa()


@caso
def varias_telas_adota_so_a_tela_mudada():
    fotos = montar()
    mesa_ligar('claro', telas=2)
    os.environ['MACBOOK_FUNDO_TELAS'] = '1680x1050,1920x1080'
    cli('aplicar', 'Pomar-Serra')
    cli('todas-as-telas', 'nao')
    cli('aplicar', 'Pomar-Lago', '--tela', '1')
    plasma_escolhe('file://' + str(fotos / 'b.png'), tela=1)
    f.atualizar('login')
    c = cfg()
    assert c['principal']['id'] == 'Pomar-Serra' and c['por_tela']['1']['caminho'] == str(fotos / 'b.png'), c
    assert 'Pomar-Serra' in na_mesa(0) and na_mesa(1).endswith('b.png')
    # com "todas as telas", a escolha numa tela vale para todas
    cli('todas-as-telas', 'sim')
    plasma_escolhe('file://' + str(fotos / 'a.jpg'), tela=1)
    f.atualizar('tempo')
    assert cfg()['principal']['caminho'] == str(fotos / 'a.jpg') and na_mesa(0).endswith('a.jpg')


@caso
def servico_adota_a_escolha_do_plasma_sozinho():
    import subprocess
    import time
    fotos = montar()
    mesa_ligar('claro')
    cli('aplicar', 'Pomar-Serra')
    amb = {**os.environ, 'DBUS_SESSION_BUS_ADDRESS': 'unix:path=/nao/existe', 'MACBOOK_FUNDO_OLHAR': '0.3'}
    p = subprocess.Popen([sys.executable, str(MOD), 'vigiar'], env=amb, stdout=subprocess.DEVNULL,
                         stderr=subprocess.PIPE, text=True)
    try:
        time.sleep(1.5)
        plasma_escolhe('file://' + str(fotos / 'a.jpg'))
        rc = CASA / '.config/plasma-org.kde.plasma.desktop-appletsrc'
        rc.write_text('[Containments][1]\n')          # o Plasma regravou o appletsrc
        for _ in range(40):
            if cfg()['principal'].get('tipo') == 'arquivo':
                break
            time.sleep(0.1)
        assert cfg()['principal'] == {'tipo': 'arquivo', 'caminho': str(fotos / 'a.jpg'), 'ajuste': 'preencher'}, cfg()
        assert str(fotos / 'a.jpg') in bloqueio() and p.poll() is None
    finally:
        p.terminate()
        p.wait(5)


@caso
def layout_nao_pinta_o_fundo_por_cima():
    """O macbook-layout (primeiro login, instalação, "Restaurar") pintava o MacTahoe direto no Plasma."""
    import subprocess
    lay = AQUI.parent / 'macos' / 'macbook-layout'
    if not lay.exists():
        return
    montar()
    bin_ = BASE / 'bin'
    shutil.rmtree(bin_, ignore_errors=True)
    bin_.mkdir()
    log = BASE / 'layout.log'
    for n, corpo in (('qdbus', 'printf "%s\\n" "$*" >> "$LOG"; echo 1; echo pronto'), ('gsettings', 'true'),
                     ('pgrep', 'exit 1'), ('pkill', 'true'), ('macbook-fundo', 'echo "FUNDO $*" >> "$LOG"')):
        (bin_ / n).write_text(f'#!/bin/sh\n{corpo}\n')
        (bin_ / n).chmod(0o755)
    (CASA / '.config/plank/dock1/launchers').mkdir(parents=True)
    (CASA / '.config/plank/dock1/launchers/01-x.dockitem').write_text('x')
    amb = {**os.environ, 'PATH': f'{bin_}:/usr/bin:/bin', 'LOG': str(log)}
    subprocess.run(['bash', str(lay)], env=amb, capture_output=True, timeout=60)
    t = log.read_text()
    assert 'evaluateScript' in t and 'if (0) desktops()' in t, t[-800:]
    assert 'FUNDO atualizar --motivo login --forcar' in t, t
    # sem o macbook-fundo, continua pintando o MacTahoe do modo
    (bin_ / 'macbook-fundo').unlink()
    log.unlink()
    subprocess.run(['bash', str(lay)], env=amb, capture_output=True, timeout=60)
    assert 'if (1) desktops()' in log.read_text()


def main():
    so = os.environ.get('SO', '')
    sel = [c for c in casos if so in c.__name__]
    ok = 0
    for c in sel:
        try:
            c()
            ok += 1
            print(f'OK    fundo: {c.__name__.replace("_", " ")}')
        except Exception as e:
            print(f'FALHA fundo: {c.__name__.replace("_", " ")}\n        → {e!r}')
            if os.environ.get('DEPURAR'):
                traceback.print_exc()
    print(f'== Plano de Fundo: {ok}/{len(sel)} OK')
    shutil.rmtree(BASE, ignore_errors=True)
    return 0 if ok == len(sel) else 1


if __name__ == '__main__':
    sys.exit(main())
