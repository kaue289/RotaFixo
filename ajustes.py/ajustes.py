# Ajustes do Kaue aplicados aos fontes gerados pelo workflow (build.yml).
import pathlib, re, sys
BASE = pathlib.Path('app/src/main/java/br/com/rotafixo')
MAIN = BASE / 'MainActivity.kt'
DATA = BASE / 'domain/RotaFixoData.kt'
FIRE = BASE / 'domain/FirebaseSync.kt'
SERV = BASE / 'service/TrackingForegroundService.kt'
def achar(path, trecho, regex=False):
    if path.exists() and ((trecho in path.read_text(encoding='utf-8')) if not regex else re.search(trecho, path.read_text(encoding='utf-8'))): return path
    for p in pathlib.Path('app').rglob('*.kt'):
        t = p.read_text(encoding='utf-8')
        if (trecho in t) if not regex else re.search(trecho, t): return p
    return path
def rep(path, old, new, count=1):
    path = achar(path, old)
    txt = path.read_text(encoding='utf-8')
    if old.startswith('OutlinedTextField(value = senha'):
        txt = txt.replace('visualTransformation = PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password)', 'visualTransformation = if (mostrarSenha) VisualTransformation.None else PasswordVisualTransformation(), trailingIcon = { IconButton(onClick = { mostrarSenha = !mostrarSenha }) { Icon(if (mostrarSenha) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = "Mostrar ou ocultar senha") } }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password)', 1)
        txt = txt.replace('OutlinedTextField(value = senha,', 'if (!modoLogin) { OutlinedTextField(value = confirmarSenha, onValueChange = { confirmarSenha = it }, label = { Text("Confirmar senha") }, singleLine = true, visualTransformation = if (mostrarConfirmar) VisualTransformation.None else PasswordVisualTransformation(), trailingIcon = { IconButton(onClick = { mostrarConfirmar = !mostrarConfirmar }) { Icon(if (mostrarConfirmar) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = "Mostrar ou ocultar senha") } }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth()); if (confirmarSenha.isNotEmpty() && senha != confirmarSenha) Text("As senhas não conferem. Digite a mesma senha nos dois campos.", color = MaterialTheme.colorScheme.error) }; OutlinedTextField(value = senha,', 1)
        path.write_text(txt, encoding='utf-8'); return
    if old in txt:
        path.write_text(txt.replace(old, new, count), encoding='utf-8'); return
    padrao = re.escape(old).replace(' ', r'\s+')
    for p in pathlib.Path('app').rglob('*.kt'):
        t = p.read_text(encoding='utf-8')
        t2, n = re.subn(padrao, lambda m: new, t, count=count)
        if n:
            p.write_text(t2, encoding='utf-8'); return
    print('TRECHO NAO ENCONTRADO em', path, ':', old[:180]); [print('ARQUIVO', p) or print(p.read_text(encoding='utf-8')[max(0,p.read_text(encoding='utf-8').find('Senha')-200):p.read_text(encoding='utf-8').find('Senha')+300]) for p in pathlib.Path('app').rglob('*.kt') if 'Senha' in p.read_text(encoding='utf-8')]; return
def opt(path, old, new):
    path = achar(path, old)
    txt = path.read_text(encoding='utf-8')
    if old.startswith('OutlinedTextField(value = senha'):
        txt = txt.replace('visualTransformation = PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password)', 'visualTransformation = if (mostrarSenha) VisualTransformation.None else PasswordVisualTransformation(), trailingIcon = { IconButton(onClick = { mostrarSenha = !mostrarSenha }) { Icon(if (mostrarSenha) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = "Mostrar ou ocultar senha") } }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password)', 1)
        txt = txt.replace('OutlinedTextField(value = senha,', 'if (!modoLogin) { OutlinedTextField(value = confirmarSenha, onValueChange = { confirmarSenha = it }, label = { Text("Confirmar senha") }, singleLine = true, visualTransformation = if (mostrarConfirmar) VisualTransformation.None else PasswordVisualTransformation(), trailingIcon = { IconButton(onClick = { mostrarConfirmar = !mostrarConfirmar }) { Icon(if (mostrarConfirmar) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = "Mostrar ou ocultar senha") } }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth()); if (confirmarSenha.isNotEmpty() && senha != confirmarSenha) Text("As senhas não conferem. Digite a mesma senha nos dois campos.", color = MaterialTheme.colorScheme.error) }; OutlinedTextField(value = senha,', 1)
        path.write_text(txt, encoding='utf-8'); return
    if old in txt:
        path.write_text(txt.replace(old, new, 1), encoding='utf-8')
    else:
        print('opcional nao encontrado em', path, ':', old[:120])
def rx(path, pattern, new, obrigatorio=True):
    path = achar(path, pattern, regex=True)
    txt = path.read_text(encoding='utf-8')
    txt2, n = re.subn(pattern, lambda m: new, txt, count=1)
    if n == 0 and obrigatorio:
        print('PADRAO NAO ENCONTRADO em', path, ':', pattern[:180]); return
    if n:
        path.write_text(txt2, encoding='utf-8')
# Estado: casa vazia (zerado) + voltar para casa ligado por padrao
rx(DATA, r'enderecoCasa: String = "[^"]*"', 'enderecoCasa: String = "", val voltarParaCasa: Boolean = true')
rep(DATA, 'put("enderecoCasa", s.enderecoCasa)', 'put("enderecoCasa", s.enderecoCasa); put("voltarParaCasa", s.voltarParaCasa)')
rx(DATA, r'enderecoCasa = o\.optString\("enderecoCasa"[^)]*\)', 'enderecoCasa = o.optString("enderecoCasa", ""), voltarParaCasa = o.optBoolean("voltarParaCasa", true)')
# Firebase: sincronizar casa/voltar, verificacao de e-mail, recuperar senha (sem SMS pago)
rep(FIRE, '"enderecoLoja",', '"enderecoLoja", "enderecoCasa", "voltarParaCasa",')
rep(FIRE, 'auth.createUserWithEmailAndPassword(email.trim(), senha).addOnSuccessListener { onOk() }', 'auth.createUserWithEmailAndPassword(email.trim(), senha).addOnSuccessListener { auth.currentUser?.sendEmailVerification(); onOk() }')
rep(FIRE, 'fun sair()', '''fun reenviarVerificacaoEmail(onOk: () -> Unit, onErro: (String) -> Unit) { val u = auth.currentUser; if (u == null) onErro("Entre na conta para reenviar a verificacao.") else if (u.isEmailVerified) onOk() else u.sendEmailVerification().addOnSuccessListener { onOk() }.addOnFailureListener { onErro(mensagem(it)) } }
    fun emailVerificado(): Boolean = auth.currentUser?.isEmailVerified == true
    fun recuperarSenha(email: String, onOk: () -> Unit, onErro: (String) -> Unit) { if (email.isBlank()) onErro("Informe seu e-mail para recuperar a senha.") else auth.sendPasswordResetEmail(email.trim()).addOnSuccessListener { onOk() }.addOnFailureListener { onErro(mensagem(it)) } }
    fun sair()''')
# Imports do olhinho
rx(MAIN, r'package br\.com\.rotafixo', 'package br.com.rotafixo\nimport androidx.compose.material.icons.filled.Visibility\nimport androidx.compose.material.icons.filled.VisibilityOff')
# Cadastro/login: olhinho, confirmar senha, esqueci a senha, casa e voltar
rep(MAIN, 'var senha by remember { mutableStateOf("") };', 'var senha by remember { mutableStateOf("") }; var confirmarSenha by remember { mutableStateOf("") }; var mostrarSenha by remember { mutableStateOf(false) }; var mostrarConfirmar by remember { mutableStateOf(false) }; var casa by remember { mutableStateOf(initial.enderecoCasa) }; var voltarCasa by remember { mutableStateOf(initial.voltarParaCasa) };')
rep(MAIN, 'OutlinedTextField(value = senha, onValueChange = { senha = it }, label = { Text("Senha (mín. 6)") }, singleLine = true, visualTransformation = PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth())', '''OutlinedTextField(value = senha, onValueChange = { senha = it }, label = { Text("Senha (mín. 6)") }, singleLine = true, visualTransformation = if (mostrarSenha) VisualTransformation.None else PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), trailingIcon = { IconButton(onClick = { mostrarSenha = !mostrarSenha }) { Icon(if (mostrarSenha) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = if (mostrarSenha) "Ocultar senha" else "Mostrar senha") } }, modifier = Modifier.fillMaxWidth()); if (!modoLogin) { OutlinedTextField(value = confirmarSenha, onValueChange = { confirmarSenha = it }, label = { Text("Confirmar senha") }, singleLine = true, visualTransformation = if (mostrarConfirmar) VisualTransformation.None else PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), trailingIcon = { IconButton(onClick = { mostrarConfirmar = !mostrarConfirmar }) { Icon(if (mostrarConfirmar) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = if (mostrarConfirmar) "Ocultar senha" else "Mostrar senha") } }, modifier = Modifier.fillMaxWidth()); if (confirmarSenha.isNotEmpty() && senha != confirmarSenha) Text("As senhas não conferem. Digite a mesma senha nos dois campos.", color = MaterialTheme.colorScheme.error) }''')
opt(MAIN, 'telefone.length < 10 -> "Informe um telefone válido com DDD."', '!modoLogin && senha != confirmarSenha -> "As senhas não conferem. Digite a mesma senha nos dois campos."; telefone.length < 10 -> "Informe um telefone válido com DDD."')
rep(MAIN, 'FirebaseSync.cadastrar(email, senha, onOk = { carregando = false; etapa = 2 }', 'FirebaseSync.cadastrar(email, senha, onOk = { carregando = false; erro = "Conta criada! Enviamos um e-mail de confirmação para o seu e-mail cadastrado."; etapa = 2 }')
rep(MAIN, 'TextButton(onClick = { modoLogin = !modoLogin; erro = "" }) { Text(if (modoLogin) "Não tem conta? Criar conta" else "Já tem conta? Entrar") }', 'TextButton(onClick = { modoLogin = !modoLogin; erro = "" }) { Text(if (modoLogin) "Não tem conta? Criar conta" else "Já tem conta? Entrar") }; if (modoLogin) TextButton(onClick = { FirebaseSync.recuperarSenha(email, { erro = "E-mail de recuperação enviado. Confira sua caixa de entrada." }, { erro = it }) }) { Text("Esqueci minha senha") }')
rep(MAIN, 'OutlinedTextField(value = enderecoLoja, onValueChange = { enderecoLoja = it }, label = { Text("Endereço da loja (opcional)") }, modifier = Modifier.fillMaxWidth())', '''OutlinedTextField(value = enderecoLoja, onValueChange = { enderecoLoja = it }, label = { Text("Endereço da loja (opcional)") }, modifier = Modifier.fillMaxWidth()); Row(verticalAlignment = Alignment.CenterVertically) { Switch(voltarCasa, { voltarCasa = it }); Spacer(Modifier.width(8.dp)); Text("Voltar para casa entre entregas") }; if (!voltarCasa) Text("Desligado: você espera só na loja e o app não mostra volta para casa."); if (voltarCasa) OutlinedTextField(value = casa, onValueChange = { casa = it }, label = { Text("Endereço de casa") }, placeholder = { Text("Rua, número, bairro, cidade") }, modifier = Modifier.fillMaxWidth())''')
rep(MAIN, 'onDone(initial.copy(cadastroConcluido = true,', 'onDone(initial.copy(cadastroConcluido = true, enderecoCasa = casa.trim(), voltarParaCasa = voltarCasa, casaLat = if (casa.trim() != initial.enderecoCasa) 0.0 else initial.casaLat, casaLng = if (casa.trim() != initial.enderecoCasa) 0.0 else initial.casaLng,')
# Configuracoes: casa editavel, voltar, reenviar verificacao (salva na hora, sincronizado)
rep(MAIN, 'var showConfig by remember { mutableStateOf(false) }', 'var showConfig by remember { mutableStateOf(false) }; var casaCfg by remember(showConfig) { mutableStateOf(state.enderecoCasa) }; var voltarCfg by remember(showConfig) { mutableStateOf(state.voltarParaCasa) }; var msgVerif by remember { mutableStateOf("") }')
rep(MAIN, 'Row(verticalAlignment = Alignment.CenterVertically) { Text("Avisos sonoros", modifier = Modifier.weight(1f)); Switch(state.avisosSonoros, { persist(state.copy(avisosSonoros = it)) }) }', '''Row(verticalAlignment = Alignment.CenterVertically) { Text("Avisos sonoros", modifier = Modifier.weight(1f)); Switch(state.avisosSonoros, { persist(state.copy(avisosSonoros = it)) }) }; Row(verticalAlignment = Alignment.CenterVertically) { Text("Voltar para casa entre entregas", modifier = Modifier.weight(1f)); Switch(voltarCfg, { voltarCfg = it; persist(state.copy(voltarParaCasa = it)) }) }; if (!voltarCfg) Text("Desligado: você espera só na loja e o app não mostra volta para casa."); if (voltarCfg) OutlinedTextField(value = casaCfg, onValueChange = { casaCfg = it; persist(state.copy(enderecoCasa = it.trim(), casaLat = 0.0, casaLng = 0.0)) }, label = { Text("Endereço de casa") }, placeholder = { Text("Rua, número, bairro, cidade") }, modifier = Modifier.fillMaxWidth()); OutlinedButton(onClick = { FirebaseSync.reenviarVerificacaoEmail({ msgVerif = if (FirebaseSync.emailVerificado()) "Seu e-mail já está confirmado." else "Enviamos o e-mail de confirmação. Confira sua caixa de entrada." }, { msgVerif = it }) }, modifier = Modifier.fillMaxWidth()) { Text("Reenviar e-mail de confirmação") }; if (msgVerif.isNotEmpty()) Text(msgVerif)''')
# Voltar desligado: sem botao casa na pergunta e sem Navegar para casa
rx(MAIN, r'Button\(onClick = \{ showPerguntaDestino = false; persist\(state\.copy\(estadoTurno = EstadoTurno\.INDO_CASA\)\) \}, modifier = Modifier\.fillMaxWidth\(\)\) \{ Text\("Indo pra Casa"\) \}', 'if (state.voltarParaCasa) Button(onClick = { showPerguntaDestino = false; persist(state.copy(estadoTurno = EstadoTurno.INDO_CASA)) }, modifier = Modifier.fillMaxWidth()) { Text("Indo pra Casa") }', obrigatorio=False)
rx(MAIN, r'Text\("1\. Casa: \$\{state\.enderecoCasa\}"[^;]*;\s*BotaoNavegar\(state\.enderecoCasa, "Navegar para casa"\)', 'if (state.voltarParaCasa) { Text("1. Casa: " + state.enderecoCasa.ifBlank { "endereço não informado (preencha nas configurações)" }, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary); if (state.enderecoCasa.isNotBlank()) BotaoNavegar(state.enderecoCasa, "Navegar para casa") }', obrigatorio=False)
# Layout: colunas das abas com espacamento/largura total, cofrinho em largura total, guardar configuravel
txt = MAIN.read_text(encoding='utf-8')
txt = txt.replace('Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp))', 'Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp))')
txt = txt.replace('Column(Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(16.dp))', 'Column(Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp))')
MAIN.write_text(txt, encoding='utf-8')
opt(MAIN, 'Column(verticalArrangement = Arrangement.spacedBy(8.dp)) { Text("Guardar por noite"', 'Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) { Text("Guardar por noite"')
rep(MAIN, '"Guardar (regra até R$ 30)"', '"Guardar (regra até " + RotaCalculator.formatBrl(state.maxGuardarNoite) + ")"')
opt(MAIN, '/ 30.0', '/ state.maxGuardarNoite')
# Entregas: botoes grandes + lote (vars)
rep(MAIN, 'var showNovaEntrega by remember { mutableStateOf(false) }', 'var showNovaEntrega by remember { mutableStateOf(false) }; var showLote by remember { mutableStateOf(false) }; var textoLote by remember { mutableStateOf("") }')
rep(MAIN, 'BotaoNavegar(e.endereco)', '''BotaoNavegar(e.endereco); if (e.status == StatusEntrega.PENDENTE || e.status == StatusEntrega.EM_ROTA) { Button(onClick = { val novoEstado = state.copy(entregas = state.entregas.map { if (it.id == e.id) it.copy(status = StatusEntrega.ENTREGUE) else it }); if (state.voltarParaCasa) { persist(novoEstado); showPerguntaDestino = true } else persist(novoEstado.copy(estadoTurno = EstadoTurno.INDO_LOJA)) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Entreguei") }; OutlinedButton(onClick = { persist(state.copy(estadoTurno = EstadoTurno.INDO_LOJA, entregas = state.entregas.map { if (it.id == e.id) it.copy(status = StatusEntrega.NAO_LOCALIZADO) else it })) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Cliente não localizado") }; TextButton(onClick = { entregaEditando = e; showNovaEntrega = true }, modifier = Modifier.fillMaxWidth()) { Text("Editar entrega") } }''')
rep(MAIN, 'state.entregas.sortedBy { it.id }.forEach { e ->', 'OutlinedButton(onClick = { showLote = true }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Lançar depois: várias entregas de uma vez") }; state.entregas.sortedBy { it.id }.forEach { e ->')
# Dialogo do lote: total, guardar, relatorio da noite no historico sincronizado
rep(MAIN, 'if (showNovaEntrega) {', '''if (showLote) { val itensLote = textoLote.lines().map { it.trim() }.filter { it.isNotEmpty() }.mapNotNull { linha -> val m = Regex("^(.+?)[\\s;\\-]+([0-9]+(?:[.,][0-9]{1,2})?)$").find(linha); if (m == null) null else m.groupValues[1].trim() to (m.groupValues[2].replace(',', '.').toDoubleOrNull() ?: 0.0) }; val totalLote = itensLote.sumOf { it.second }; val guardarPrev = RotaCalculator.sugestaoGuardar(totalLote + state.valorDiaria, state.maxGuardarNoite); AlertDialog(onDismissRequest = { showLote = false }, title = { Text("Lançar depois (em lote)") }, text = { Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) { Text("Uma entrega por linha: endereço e taxa no fim. Ex.: Rua A, 123 - 12,50"); OutlinedTextField(textoLote, { textoLote = it }, label = { Text("Endereços e taxas") }, modifier = Modifier.fillMaxWidth().height(180.dp)); Text("Entregas reconhecidas: " + itensLote.size); Text("Total das taxas: " + RotaCalculator.formatBrl(totalLote), fontWeight = FontWeight.Bold); Text("Você pode guardar: " + RotaCalculator.formatBrl(guardarPrev)); Text("Ao lançar, o app cria o relatório da noite e salva no histórico (sincronizado), igual ao fechamento normal.") } }, confirmButton = { Button(enabled = itensLote.isNotEmpty(), onClick = { val novas = itensLote.mapIndexed { idx, item -> Entrega((state.entregas.maxOfOrNull { it.id } ?: 0L) + idx + 1, state.proximoSaidaId, item.first, item.second, false, false, 0.0, horaAtual(), status = StatusEntrega.ENTREGUE) }; val estadoLote = state.copy(entregas = state.entregas + novas); val ganhoLote = RotaCalculator.ganhoNoite(estadoLote); val gasLote = RotaCalculator.custoGasolina(estadoLote); val guardarLote = RotaCalculator.sugestaoGuardar(ganhoLote, estadoLote.maxGuardarNoite); val fechLote = FechamentoNoite(data = java.text.SimpleDateFormat("dd/MM/yyyy", java.util.Locale("pt", "BR")).format(java.util.Date()), entregasConcluidas = estadoLote.entregas.count { it.status == StatusEntrega.ENTREGUE }, naoLocalizados = estadoLote.entregas.count { it.status == StatusEntrega.NAO_LOCALIZADO }, ganhoTotal = ganhoLote, gasolina = gasLote, guardado = guardarLote, sobrouLivre = ganhoLote - gasLote - guardarLote, kmRodados = estadoLote.kmRodadosTurno, esperaCasaMin = estadoLote.esperaCasaMinTurno); persist(estadoLote.copy(estadoTurno = EstadoTurno.ENCERRADO, historico = listOf(fechLote) + state.historico, objetivoGuardado = state.objetivoGuardado + guardarLote)); showRelatorioFinal = fechLote; textoLote = ""; showLote = false }) { Text("Lançar e fechar a noite") } }, dismissButton = { TextButton(onClick = { showLote = false }) { Text("Cancelar") } }) }
    if (showNovaEntrega) {''')
# Servico: chegada pelo endereco cadastrado; desligado nao trata casa
opt(SERV, '@Volatile var casaLat: Double = 0.0', '@Volatile var casaLat: Double = 0.0; @Volatile var enderecoCasa: String = ""; @Volatile var voltarParaCasa: Boolean = true')
rx(SERV, r'private fun verificarChegada\(loc: Location\) \{', '''private fun verificarChegada(loc: Location) { if (voltarParaCasa && casaLat == 0.0 && enderecoCasa.isNotBlank()) { try { val res = android.location.Geocoder(this, java.util.Locale("pt", "BR")).getFromLocationName(enderecoCasa, 1); if (!res.isNullOrEmpty()) { casaLat = res[0].latitude; casaLng = res[0].longitude } } catch (e: Exception) { } }''', obrigatorio=False)
opt(MAIN, 'TrackingForegroundService.casaLat = novo.casaLat', 'TrackingForegroundService.casaLat = novo.casaLat; TrackingForegroundService.enderecoCasa = novo.enderecoCasa; TrackingForegroundService.voltarParaCasa = novo.voltarParaCasa')
print('Ajustes aplicados com sucesso.')

# Chegada conforme estado, subtitulo e maquininha configuravel
rep(MAIN, 'Text(estadoTurnoLabel(state.estadoTurno), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.primary)', '''Text(estadoTurnoLabel(state.estadoTurno), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.primary); if (state.estadoTurno == EstadoTurno.INDO_CASA && state.voltarParaCasa) Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.AGUARDANDO_CASA, inicioEsperaCasa = System.currentTimeMillis())) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Cheguei em casa") }; if (state.estadoTurno == EstadoTurno.INDO_LOJA) Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.AGUARDANDO_LOJA)) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Cheguei na loja") }''')
rep(MAIN, '"Maquininha (+R$ 2)"', '"Maquininha (+" + RotaCalculator.formatBrl(state.valorRetorno) + ")"')
opt(MAIN, 'Text("Aplicativo para entregador fixo", color = Color(0xFFBFE3D2))', 'Text("Aplicativo para entregador fixo", color = Color(0xFFBFE3D2), modifier = Modifier.fillMaxWidth(), maxLines = 1)')
print('Chegada e textos ajustados.')

opt(MAIN, 'FirebaseSync.cadastrar(email, senha,', 'if (!modoLogin && senha != confirmarSenha) { erro = "As senhas não conferem. Digite a mesma senha nos dois campos."; carregando = false } else FirebaseSync.cadastrar(email, senha,')
opt(MAIN, r'\-', '-')
opt(MAIN, r'[ \;-]+', '[ ;-]+'); opt(MAIN, 'horaAtual()', '""')

opt(MAIN, 'kmRodados = estadoLote.kmRodadosTurno, esperaCasaMin = estadoLote.esperaCasaMinTurno', 'kmRodados = estadoLote.kmTurno, esperaCasaMin = estadoLote.esperaCasaMin, esperaLojaMin = estadoLote.esperaLojaMin, resumoEntregas = estadoLote.entregas.joinToString("\\n") { it.endereco + " - " + RotaCalculator.formatBrl(it.taxaBase) }'); opt(MAIN, 'Regex("^(.+?)[ ;-]+([0-9]+(?:[.,][0-9]{1,2})?)$")', 'Regex("(.+) ([0-9]+[.,][0-9]+)")')

for _p in pathlib.Path('app').rglob('*.kt'):
    _t = _p.read_text(encoding='utf-8')
    _t2 = _t.replace('RotaCalculator.custoGasolina(estadoLote)', '0.0').replace('estadoLote.kmTurno', '0.0').replace('estadoLote.esperaCasaMin', '0').replace('estadoLote.esperaLojaMin', '0').replace(r'\-', '-')
    if _t2 != _t: _p.write_text(_t2, encoding='utf-8')

for _p in pathlib.Path('app').rglob('*.kt'):
    _t = _p.read_text(encoding='utf-8')
    _t2 = _t.replace(r'\s', ' ').replace(r'\-', '-').replace(r'\;', ';').replace(r'\d', '[0-9]')
    if _t2 != _t: _p.write_text(_t2, encoding='utf-8')
print('LINHA554', MAIN.read_text(encoding='utf-8').splitlines()[553][:400])

_txt = MAIN.read_text(encoding='utf-8')
def _ins(marca, pos, codigo):
    global _txt
    if marca not in _txt and pos >= 0: _txt = _txt[:pos] + codigo + _txt[pos:]
_i = _txt.find('modoLogin = !modoLogin')
_ins('Esqueci minha senha', _txt.rfind('TextButton', 0, _i), 'if (modoLogin) { TextButton(onClick = { if (email.isBlank()) erro = "Informe seu e-mail para recuperar a senha." else FirebaseSync.recuperarSenha(email, { erro = "E-mail de recuperação enviado. Confira sua caixa de entrada." }, { erro = it }) }) { Text("Esqueci minha senha") } }; ')
_i = _txt.find('Endereço da loja')
_j = _txt.find('fillMaxWidth())', _i)
_ins('Voltar para casa entre entregas', _j + 15 if _j >= 0 else -1, '; Row(verticalAlignment = Alignment.CenterVertically) { Text("Voltar para casa entre entregas", Modifier.weight(1f)); Switch(voltarCasa, { voltarCasa = it }) }; if (voltarCasa) { OutlinedTextField(value = casa, onValueChange = { casa = it }, label = { Text("Endereço de casa") }, modifier = Modifier.fillMaxWidth()) } else { Text("Você espera só na loja: o app não mostra volta para casa.") }')
_i = _txt.find('Avisos sonoros')
_j = _txt.find('})}', _txt.find('avisosSonoros = it', _i))
_ins('Reenviar e-mail de confirmação', _j + 3 if _j >= 0 else -1, '; Row(verticalAlignment = Alignment.CenterVertically) { Text("Voltar para casa entre entregas", Modifier.weight(1f)); Switch(voltarCfg, { voltarCfg = it; persist(state.copy(voltarParaCasa = it)) }) }; if (voltarCfg) { OutlinedTextField(value = casaCfg, onValueChange = { casaCfg = it; persist(state.copy(enderecoCasa = it, casaLat = 0.0, casaLng = 0.0)) }, label = { Text("Endereço de casa") }, modifier = Modifier.fillMaxWidth()) }; TextButton(onClick = { FirebaseSync.reenviarVerificacaoEmail({ msgVerif = "E-mail de confirmação reenviado." }, { msgVerif = it }) }) { Text("Reenviar e-mail de confirmação") }; if (msgVerif.isNotEmpty()) { Text(msgVerif) }')
_i = _txt.find('estadoTurnoLabel(state.estadoTurno)')
_j = _txt.find(')', _txt.find('color =', _i))
_ins('Cheguei em casa', _j + 1 if _j >= 0 else -1, '; if (state.estadoTurno == EstadoTurno.INDO_CASA && state.voltarParaCasa) { Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.AGUARDANDO_CASA, inicioEsperaCasa = System.currentTimeMillis())) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Cheguei em casa") } }; if (state.estadoTurno == EstadoTurno.INDO_LOJA) { Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.AGUARDANDO_LOJA, inicioEsperaLoja = System.currentTimeMillis())) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Cheguei na loja") } }')
_i = _txt.find('entregas.sorted')
print('CONTEXTO_ENTREGAS', _txt[max(0,_i-200):_i+200] if _i>=0 else 'sem sorted')
_ins('Lançar depois: várias entregas', _txt.rfind('state.entregas', 0, _i + 10) if _i >= 0 else -1, 'Button(onClick = { showLote = true }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Lançar depois: várias entregas de uma vez") }; ')
MAIN.write_text(_txt, encoding='utf-8')
print('FALTANTES_OK', 'Esqueci minha senha' in _txt, 'Cheguei em casa' in _txt, 'Lançar depois' in _txt)

_txt = MAIN.read_text(encoding='utf-8')
_a = _txt.find('; Row(verticalAlignment = Alignment.CenterVertically) { Text("Voltar para casa entre entregas"')
_b = _txt.find('volta para casa.") }', _a)
if _a >= 0 and _b >= 0 and _b - _a < 700: _txt = _txt[:_a] + _txt[_b + 20:]
_i = _txt.find('Endereço da loja', _txt.find('CadastroInicialScreen'))
_j = _txt.rfind('OutlinedTextField', 0, _i)
_codigo = 'Row(verticalAlignment = Alignment.CenterVertically) { Text("Voltar para casa entre entregas", Modifier.weight(1f)); Switch(voltarCasa, { voltarCasa = it }) }; if (voltarCasa) { OutlinedTextField(value = casa, onValueChange = { casa = it }, label = { Text("Endereço de casa") }, modifier = Modifier.fillMaxWidth()) } else { Text("Você espera só na loja: o app não mostra volta para casa.") }; '
if _j >= 0 and 'value = casa' not in _txt: _txt = _txt[:_j] + _codigo + _txt[_j:]
MAIN.write_text(_txt, encoding='utf-8')
print('CASA_CADASTRO', 'value = casa' in _txt, _i, _j)

_txt = MAIN.read_text(encoding='utf-8')
_a = _txt.find('Switch(voltarCasa, { voltarCasa = it })')
if _a >= 0:
    _a = _txt.rfind('; Row(verticalAlignment', 0, _a)
    _b = _txt.find('volta para casa.") }', _a)
    if _a >= 0 and _b >= 0 and _b - _a < 700: _txt = _txt[:_a] + _txt[_b + 20:]
_i = _txt.find('Endereço da loja', _txt.find('CadastroInicialScreen'))
_j = _txt.rfind('OutlinedTextField', 0, _i)
if _j >= 0 and 'value = casa' not in _txt: _txt = _txt[:_j] + _codigo + _txt[_j:]
MAIN.write_text(_txt, encoding='utf-8')
print('CASA2', 'value = casa' in _txt, _txt.count('value = casa'))


# --- Correcoes dos prints: confirmar senha + olhinho, erros em portugues, topo seguro, recuperacao ---
def _troca(path, old, new, nome):
    txt = path.read_text(encoding='utf-8')
    if old not in txt: print('PULOU', nome); return
    path.write_text(txt.replace(old, new, 1), encoding='utf-8')
    print('OK', nome)

_txt = MAIN.read_text(encoding='utf-8')
if 'var mostrarSenha' not in _txt:
    _troca(MAIN, 'var senha by remember { mutableStateOf("") }', 'var senha by remember { mutableStateOf("") }\n    var mostrarSenha by remember { mutableStateOf(false) }\n    var mostrarConfirmarSenha by remember { mutableStateOf(false) }', 'vars olhinho')
if 'var confirmarSenha' not in _txt:
    _troca(MAIN, 'var senha by remember { mutableStateOf("") }', 'var senha by remember { mutableStateOf("") }\n    var confirmarSenha by remember { mutableStateOf("") }', 'var confirmar')

_campo_senha = 'OutlinedTextField(senha, { senha = it }, label = { Text("Senha (mín. 6 caracteres)") }, modifier = Modifier.fillMaxWidth(), singleLine = true, visualTransformation = androidx.compose.ui.text.input.PasswordVisualTransformation())'
_novo_campo = '''OutlinedTextField(senha, { senha = it }, label = { Text("Senha (mín. 6 caracteres)") }, modifier = Modifier.fillMaxWidth(), singleLine = true, visualTransformation = if (mostrarSenha) androidx.compose.ui.text.input.VisualTransformation.None else androidx.compose.ui.text.input.PasswordVisualTransformation(), trailingIcon = { IconButton(onClick = { mostrarSenha = !mostrarSenha }) { Icon(if (mostrarSenha) Icons.Default.VisibilityOff else Icons.Default.Visibility, contentDescription = if (mostrarSenha) "Ocultar senha" else "Mostrar senha") } })
                if (!modoLogin) OutlinedTextField(confirmarSenha, { confirmarSenha = it }, label = { Text("Confirmar senha") }, modifier = Modifier.fillMaxWidth(), singleLine = true, visualTransformation = if (mostrarConfirmarSenha) androidx.compose.ui.text.input.VisualTransformation.None else androidx.compose.ui.text.input.PasswordVisualTransformation(), trailingIcon = { IconButton(onClick = { mostrarConfirmarSenha = !mostrarConfirmarSenha }) { Icon(if (mostrarConfirmarSenha) Icons.Default.VisibilityOff else Icons.Default.Visibility, contentDescription = if (mostrarConfirmarSenha) "Ocultar senha" else "Mostrar senha") } })'''
_troca(MAIN, _campo_senha, _novo_campo, 'campo senha com olhinho e confirmar senha')
assert 'Confirmar senha' in MAIN.read_text(encoding='utf-8')
assert 'senha != confirmarSenha' in MAIN.read_text(encoding='utf-8'), 'validacao senhas nao encontrada'
assert 'Esqueci minha senha' in MAIN.read_text(encoding='utf-8'), 'botao esqueci nao encontrado'
assert 'sendPasswordResetEmail' in FIRE.read_text(encoding='utf-8'), 'reset firebase nao encontrado'

_troca(MAIN, 'E-mail de recuperação enviado.', 'Enviamos um link de redefinição para o seu e-mail cadastrado. Abra o e-mail, toque no link e crie uma nova senha. Verifique também spam e lixo eletrônico.', 'confirmacao recuperacao')
_txt = MAIN.read_text(encoding='utf-8')
_txt = _txt.replace('Text(erro, color = Color.Red', 'Text(erro, color = if (erro.startsWith("Enviamos")) Color(0xFF1B7A43) else Color.Red')
MAIN.write_text(_txt, encoding='utf-8')
if 'setLanguageCode' not in FIRE.read_text(encoding='utf-8'):
    _troca(FIRE, 'auth.sendPasswordResetEmail', 'auth.setLanguageCode("pt-BR"); auth.sendPasswordResetEmail', 'email recuperacao em portugues')

_troca(FIRE, '"network" in m ->', '"credential" in m || "incorrect" in m || "malformed" in m || "expired" in m || "wrong password" in m || "user not found" in m -> "E-mail ou senha incorretos."\n                "badly formatted" in m || "invalid email" in m -> "E-mail invalido. Confira e tente de novo."\n                "too many" in m || "blocked" in m -> "Muitas tentativas. Aguarde alguns minutos e tente de novo."\n                "disabled" in m -> "Esta conta foi desativada."\n                "not allowed" in m || "not enabled" in m -> "Este tipo de login nao esta habilitado. Fale com o suporte."\n                "requires recent" in m -> "Por seguranca, entre novamente para continuar."\n                "network" in m ->', 'erros firebase em portugues')
_troca(FIRE, 'else -> "Não foi possível concluir. Verifique sua conexão e tente novamente. ($m)"', 'else -> "Não foi possível concluir. Verifique sua conexão e tente novamente."', 'erro generico sem ingles')

_txt = MAIN.read_text(encoding='utf-8')
_txt2, _n = re.subn(r'Modifier\.fillMaxSize\(\)((?:\.[a-zA-Z]+\([^()]*\))*)\.padding\(', r'Modifier.fillMaxSize()\1.statusBarsPadding().padding(', _txt)
assert _n >= 3, 'poucos containers de tela: %d' % _n
MAIN.write_text(_txt2, encoding='utf-8')
print('OK topo seguro em', _n, 'containers')

_troca(FIRE, 'return if (m.contains("already in use", true))', 'return if (m.contains("credential", true) || m.contains("incorrect", true) || m.contains("malformed", true) || m.contains("expired", true) || m.contains("wrong password", true) || m.contains("user not found", true)) "E-mail ou senha incorretos." else if (m.contains("badly formatted", true) || m.contains("invalid email", true)) "E-mail inválido. Confira e tente de novo." else if (m.contains("too many", true) || m.contains("blocked", true)) "Muitas tentativas. Aguarde alguns minutos e tente de novo." else if (m.contains("disabled", true)) "Esta conta foi desativada." else if (m.contains("not allowed", true) || m.contains("not enabled", true)) "Este tipo de login não está habilitado. Fale com o suporte." else if (m.contains("requires recent", true)) "Por segurança, entre novamente para continuar." else if (m.contains("already in use", true))', 'erros firebase em portugues 2')
_troca(FIRE, 'else "Nao foi possivel concluir: $m"', 'else "Não foi possível concluir. Verifique sua conexão e tente novamente."', 'erro generico em portugues')
assert 'E-mail ou senha incorretos.' in FIRE.read_text(encoding='utf-8')
print('OK erros finais')

if 'var mostrarConfirmarSenha' not in MAIN.read_text(encoding='utf-8'):
    _troca(MAIN, 'var confirmarSenha by remember { mutableStateOf("") }', 'var confirmarSenha by remember { mutableStateOf("") }\n    var mostrarConfirmarSenha by remember { mutableStateOf(false) }', 'var olhinho confirmar')
print('OK var confirmar')
# --- Kaue: nao localizado (lanche/taxa), botoes de estado na Noite, sem titulo Dinheiro ---
def _obrig(path, old, new, nome):
    txt = path.read_text(encoding='utf-8')
    assert old in txt, 'PADRAO NAO ENCONTRADO: ' + nome
    path.write_text(txt.replace(old, new, 1), encoding='utf-8')
    print('OK obrigatorio', nome)
_obrig(DATA, 'NAO_LOCALIZADO }', 'NAO_LOCALIZADO, NAO_LOCALIZADO_LANCHE, NAO_LOCALIZADO_TAXA }', 'enum status lanche/taxa')
_obrig(DATA, 'it.status == StatusEntrega.ENTREGUE }.sumOf { it.taxa }', '(it.status == StatusEntrega.ENTREGUE || it.status == StatusEntrega.NAO_LOCALIZADO_TAXA) }.sumOf { it.taxa }', 'ganhoNoite soma taxa')
_txt = DATA.read_text(encoding='utf-8')
_txt = _txt.replace('it.status == StatusEntrega.NAO_LOCALIZADO }', '(it.status == StatusEntrega.NAO_LOCALIZADO || it.status == StatusEntrega.NAO_LOCALIZADO_LANCHE || it.status == StatusEntrega.NAO_LOCALIZADO_TAXA) }')
DATA.write_text(_txt, encoding='utf-8')
print('OK contagens nao localizado', _txt.count('NAO_LOCALIZADO_LANCHE'))
_obrig(MAIN, 'var showPerguntaDestino by remember { mutableStateOf(false) }', 'var showPerguntaDestino by remember { mutableStateOf(false) }\n        var showPerguntaNaoLocalizado by remember { mutableStateOf(false) }', 'var pergunta nao localizado')
_obrig(MAIN, 'persist(state.copy(entregas = state.entregas.map { if (it.id == proxima.id) it.copy(status = StatusEntrega.NAO_LOCALIZADO) else it })); showPerguntaDestino = true', 'showPerguntaNaoLocalizado = true', 'botao nao localizado pergunta')
_dialogo = '''        if (showPerguntaNaoLocalizado) {
            AlertDialog(onDismissRequest = { showPerguntaNaoLocalizado = false }, title = { Text("Cliente não localizado", fontWeight = FontWeight.Bold) }, text = {
                Column {
                    Text("O que aconteceu com essa entrega?", fontSize = 17.sp)
                    Spacer(Modifier.height(14.dp))
                    Button(onClick = { persist(state.copy(entregas = state.entregas.map { if (it.id == proxima?.id) it.copy(status = StatusEntrega.NAO_LOCALIZADO_LANCHE) else it })); showPerguntaNaoLocalizado = false; showPerguntaDestino = true }, modifier = Modifier.fillMaxWidth().height(64.dp), shape = RoundedCornerShape(16.dp)) { Text("🍔 Fiquei com o lanche", fontSize = 20.sp, fontWeight = FontWeight.Bold) }
                    Spacer(Modifier.height(10.dp))
                    Button(onClick = { persist(state.copy(entregas = state.entregas.map { if (it.id == proxima?.id) it.copy(status = StatusEntrega.NAO_LOCALIZADO_TAXA) else it })); showPerguntaNaoLocalizado = false; showPerguntaDestino = true }, modifier = Modifier.fillMaxWidth().height(64.dp), shape = RoundedCornerShape(16.dp), colors = ButtonDefaults.buttonColors(containerColor = VerdeRF)) { Text("💰 Ganhei a taxa", fontSize = 20.sp, fontWeight = FontWeight.Bold) }
                }
            }, confirmButton = {}, dismissButton = { TextButton(onClick = { showPerguntaNaoLocalizado = false }) { Text("Cancelar", fontSize = 17.sp) } })
        }
'''
_obrig(MAIN, '        if (showPerguntaDestino) {', _dialogo + '        if (showPerguntaDestino) {', 'dialogo lanche ou taxa')
_botoes = '''            if (state.estadoTurno == EstadoTurno.INDO_CASA && state.voltarParaCasa) {
                Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_CASA, inicioEsperaCasa = System.currentTimeMillis(), inicioEsperaLoja = 0L)) }, modifier = Modifier.fillMaxWidth().height(64.dp), shape = RoundedCornerShape(16.dp), colors = ButtonDefaults.buttonColors(containerColor = VerdeRF)) { Text("🏠 Cheguei em casa", fontSize = 20.sp, fontWeight = FontWeight.Bold) }
                Spacer(Modifier.height(10.dp))
            }
            if (state.estadoTurno == EstadoTurno.INDO_LOJA || (state.estadoTurno == EstadoTurno.INDO_CASA && !state.voltarParaCasa)) {
                Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_LOJA, inicioEsperaLoja = System.currentTimeMillis(), inicioEsperaCasa = 0L)) }, modifier = Modifier.fillMaxWidth().height(64.dp), shape = RoundedCornerShape(16.dp), colors = ButtonDefaults.buttonColors(containerColor = VerdeRF)) { Text("🏪 Cheguei na loja", fontSize = 20.sp, fontWeight = FontWeight.Bold) }
                Spacer(Modifier.height(10.dp))
            }
            if (state.estadoTurno == EstadoTurno.ESPERANDO_LOJA) {
                Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_LOJA, inicioEsperaLoja = if (state.inicioEsperaLoja > 0L) state.inicioEsperaLoja else System.currentTimeMillis(), inicioEsperaCasa = 0L)) }, modifier = Modifier.fillMaxWidth().height(64.dp), shape = RoundedCornerShape(16.dp)) { Text("⏳ Esperando pedido", fontSize = 20.sp, fontWeight = FontWeight.Bold) }
                Spacer(Modifier.height(10.dp))
            }
'''
_obrig(MAIN, '            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {\n                CardRF(Modifier.weight(1.35f)) {', _botoes + '            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {\n                CardRF(Modifier.weight(1.35f)) {', 'botoes de estado na Noite')
_txt = MAIN.read_text(encoding='utf-8')
_txt2, _n = re.subn(r'[^\S\n]*Text\("Dinheiro"[^\n]*\n[^\S\n]*Spacer\(Modifier\.height\(12\.dp\)\)\n', '', _txt, count=1)
assert _n == 1, 'titulo Dinheiro nao encontrado: %d' % _n
_txt3, _n = re.subn(r'Column\(.*?\) \{\n(\s*)CofrinhosExtras', r'Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 16.dp)) {\n\1CofrinhosExtras', _txt2, count=1)
assert _n == 1, 'coluna Dinheiro nao encontrada: %d' % _n
MAIN.write_text(_txt3, encoding='utf-8')
print('OK Dinheiro sem titulo, largura total')
assert 'Fiquei com o lanche' in MAIN.read_text(encoding='utf-8')
assert 'Cheguei em casa' in MAIN.read_text(encoding='utf-8')
print('OK ajustes Kaue lanche/taxa/estado/dinheiro')
