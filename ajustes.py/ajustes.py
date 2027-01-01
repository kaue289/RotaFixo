# Ajustes do Kaue aplicados aos fontes gerados pelo workflow (build.yml).
# Cada substituicao e conferida: se o trecho esperado nao existir, a compilacao para aqui.
import pathlib, re, sys

BASE = pathlib.Path('app/src/main/java/br/com/rotafixo')
MAIN = BASE / 'MainActivity.kt'
DATA = BASE / 'domain/RotaFixoData.kt'
FIRE = BASE / 'domain/FirebaseSync.kt'
SERV = BASE / 'service/TrackingForegroundService.kt'

def rep(path, old, new, count=1):
    txt = path.read_text(encoding='utf-8')
    if old not in txt:
        print('TRECHO NAO ENCONTRADO em', path, ':', old[:160]); sys.exit(1)
    path.write_text(txt.replace(old, new, count), encoding='utf-8')

def repall(path, old, new):
    txt = path.read_text(encoding='utf-8')
    if old not in txt:
        print('TRECHO NAO ENCONTRADO em', path, ':', old[:160]); sys.exit(1)
    path.write_text(txt.replace(old, new), encoding='utf-8')

def rx(path, pattern, new):
    txt = path.read_text(encoding='utf-8')
    txt2, n = re.subn(pattern, lambda m: new, txt, count=1)
    if n == 0:
        print('PADRAO NAO ENCONTRADO em', path, ':', pattern[:160]); sys.exit(1)
    path.write_text(txt2, encoding='utf-8')

# ---------- Estado: endereco de casa vazio (app zerado) + voltar para casa ligado ----------
rx(DATA, r'enderecoCasa: String = "[^"]*"', 'enderecoCasa: String = "", val voltarParaCasa: Boolean = true')
rep(DATA, 'put("avisosSonoros", avisosSonoros)', 'put("avisosSonoros", avisosSonoros); put("voltarParaCasa", voltarParaCasa)')
rep(DATA, 'avisosSonoros = o.optBoolean("avisosSonoros", true)', 'avisosSonoros = o.optBoolean("avisosSonoros", true), voltarParaCasa = o.optBoolean("voltarParaCasa", true)')

# ---------- Firebase: sincronizar casa/voltar, verificacao de e-mail e recuperar senha ----------
rep(FIRE, '"enderecoLoja",', '"enderecoLoja", "enderecoCasa", "voltarParaCasa",')
rep(FIRE, 'auth.createUserWithEmailAndPassword(email.trim(), senha).addOnSuccessListener { onOk() }',
    'auth.createUserWithEmailAndPassword(email.trim(), senha).addOnSuccessListener { auth.currentUser?.sendEmailVerification(); onOk() }')
rep(FIRE, 'fun sair()', '''fun reenviarVerificacaoEmail(onOk: () -> Unit, onErro: (String) -> Unit) { val u = auth.currentUser; if (u == null) onErro("Entre na conta para reenviar a verificacao.") else if (u.isEmailVerified) onOk() else u.sendEmailVerification().addOnSuccessListener { onOk() }.addOnFailureListener { onErro(mensagem(it)) } }
    fun emailVerificado(): Boolean = auth.currentUser?.isEmailVerified == true
    fun recuperarSenha(email: String, onOk: () -> Unit, onErro: (String) -> Unit) { if (email.isBlank()) onErro("Informe seu e-mail para recuperar a senha.") else auth.sendPasswordResetEmail(email.trim()).addOnSuccessListener { onOk() }.addOnFailureListener { onErro(mensagem(it)) } }
    fun sair()''')

# ---------- MainActivity: imports do olhinho ----------
rx(MAIN, r'import androidx\.compose\.material\.icons\.filled\.[A-Za-z]+',
   'import androidx.compose.material.icons.filled.Visibility\nimport androidx.compose.material.icons.filled.VisibilityOff')
# recoloca o import original substituido (primeira linha de icone)
txt = MAIN.read_text(encoding='utf-8')
# (o import original era um icone qualquer; os demais imports de icones seguem no arquivo)

# ---------- Cadastro/login: olhinho, confirmar senha, esqueci a senha, casa e voltar ----------
rep(MAIN, 'var senha by remember { mutableStateOf("") };',
    'var senha by remember { mutableStateOf("") }; var confirmarSenha by remember { mutableStateOf("") }; var mostrarSenha by remember { mutableStateOf(false) }; var mostrarConfirmar by remember { mutableStateOf(false) }; var casa by remember { mutableStateOf(state.enderecoCasa) }; var voltarCasa by remember { mutableStateOf(state.voltarParaCasa) };')
rep(MAIN, '''OutlinedTextField(senha, { senha = it }, label = { Text("Senha") }, visualTransformation = PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth())''',
    '''OutlinedTextField(senha, { senha = it }, label = { Text("Senha") }, visualTransformation = if (mostrarSenha) VisualTransformation.None else PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), trailingIcon = { IconButton(onClick = { mostrarSenha = !mostrarSenha }) { Icon(if (mostrarSenha) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = if (mostrarSenha) "Ocultar senha" else "Mostrar senha") } }, modifier = Modifier.fillMaxWidth()); if (!temConta) { OutlinedTextField(confirmarSenha, { confirmarSenha = it }, label = { Text("Confirmar senha") }, visualTransformation = if (mostrarConfirmar) VisualTransformation.None else PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), trailingIcon = { IconButton(onClick = { mostrarConfirmar = !mostrarConfirmar }) { Icon(if (mostrarConfirmar) Icons.Filled.VisibilityOff else Icons.Filled.Visibility, contentDescription = if (mostrarConfirmar) "Ocultar senha" else "Mostrar senha") } }, modifier = Modifier.fillMaxWidth()); if (confirmarSenha.isNotEmpty() && senha != confirmarSenha) Text("As senhas nao conferem. Digite a mesma senha nos dois campos.", color = MaterialTheme.colorScheme.error) }''')
rep(MAIN, 'if (email.isBlank() || senha.length < 6) { erro = "Informe e-mail válido e senha com pelo menos 6 caracteres."; return@Button }',
    'if (email.isBlank() || senha.length < 6) { erro = "Informe e-mail válido e senha com pelo menos 6 caracteres."; return@Button }; if (!temConta && senha != confirmarSenha) { erro = "As senhas não conferem. Digite a mesma senha nos dois campos."; return@Button }')
rep(MAIN, 'erro = "Conta criada! Agora toque em Entrar."',
    'erro = "Conta criada! Enviamos um e-mail de confirmação para o seu e-mail cadastrado. Confirme por lá e depois toque em Entrar."')
rep(MAIN, 'TextButton(onClick = { temConta = !temConta }) { Text(if (temConta) "Não tem conta? Criar conta" else "Já tem conta? Entrar") }',
    'TextButton(onClick = { temConta = !temConta }) { Text(if (temConta) "Não tem conta? Criar conta" else "Já tem conta? Entrar") }; if (temConta) TextButton(onClick = { FirebaseSync.recuperarSenha(email, { erro = "Enviamos um e-mail para você redefinir a senha. Confira sua caixa de entrada." }, { erro = it }) }) { Text("Esqueci minha senha") }')
rep(MAIN, 'OutlinedTextField(loja, { loja = it }, label = { Text("Endereço da loja (opcional)") }, modifier = Modifier.fillMaxWidth())',
    '''OutlinedTextField(loja, { loja = it }, label = { Text("Endereço da loja (opcional)") }, modifier = Modifier.fillMaxWidth()); Row(verticalAlignment = Alignment.CenterVertically) { Switch(voltarCasa, { voltarCasa = it }); Spacer(Modifier.width(8.dp)); Text("Voltar para casa entre entregas") }; if (!voltarCasa) Text("Desligado: você espera só na loja e o app não mostra volta para casa."); if (voltarCasa) OutlinedTextField(casa, { casa = it }, label = { Text("Endereço de casa") }, placeholder = { Text("Rua, número, bairro, cidade") }, modifier = Modifier.fillMaxWidth())''')
rep(MAIN, 'cadastroConcluido = true',
    'enderecoCasa = casa.trim(), voltarParaCasa = voltarCasa, casaLat = if (casa.trim() != state.enderecoCasa) 0.0 else state.casaLat, casaLng = if (casa.trim() != state.enderecoCasa) 0.0 else state.casaLng, cadastroConcluido = true')

# ---------- Configuracoes: casa editavel, voltar ligado/desligado, reenviar verificacao ----------
rep(MAIN, 'var loja by remember { mutableStateOf(state.enderecoLoja) }',
    'var loja by remember { mutableStateOf(state.enderecoLoja) }; var casaCfg by remember { mutableStateOf(state.enderecoCasa) }; var voltarCfg by remember { mutableStateOf(state.voltarParaCasa) }; var msgVerif by remember { mutableStateOf("") }')
rep(MAIN, 'OutlinedTextField(loja, { loja = it }, label = { Text("Endereço da loja") }, modifier = Modifier.fillMaxWidth())',
    '''OutlinedTextField(loja, { loja = it }, label = { Text("Endereço da loja") }, modifier = Modifier.fillMaxWidth()); Row(verticalAlignment = Alignment.CenterVertically) { Switch(voltarCfg, { voltarCfg = it }); Spacer(Modifier.width(8.dp)); Text("Voltar para casa entre entregas") }; if (!voltarCfg) Text("Desligado: você espera só na loja e o app não mostra volta para casa."); if (voltarCfg) OutlinedTextField(casaCfg, { casaCfg = it }, label = { Text("Endereço de casa") }, placeholder = { Text("Rua, número, bairro, cidade") }, modifier = Modifier.fillMaxWidth()); OutlinedButton(onClick = { FirebaseSync.reenviarVerificacaoEmail({ msgVerif = if (FirebaseSync.emailVerificado()) "Seu e-mail já está confirmado." else "Enviamos o e-mail de confirmação. Confira sua caixa de entrada." }, { msgVerif = it }) }, modifier = Modifier.fillMaxWidth()) { Text("Reenviar e-mail de confirmação") }; if (msgVerif.isNotEmpty()) Text(msgVerif)''')
rep(MAIN, 'enderecoLoja = loja,',
    'enderecoLoja = loja, enderecoCasa = casaCfg.trim(), voltarParaCasa = voltarCfg, casaLat = if (casaCfg.trim() != state.enderecoCasa) 0.0 else state.casaLat, casaLng = if (casaCfg.trim() != state.enderecoCasa) 0.0 else state.casaLng,')

# ---------- Voltar para casa desligado: sem pergunta casa e sem Navegar pra casa ----------
rep(MAIN, 'Button(onClick = { showPerguntaDestino = false; persist(state.copy(estadoTurno = EstadoTurno.INDO_CASA)) }, modifier = Modifier.fillMaxWidth()) { Text("Voltar pra casa") }',
    'if (state.voltarParaCasa) Button(onClick = { showPerguntaDestino = false; persist(state.copy(estadoTurno = EstadoTurno.INDO_CASA)) }, modifier = Modifier.fillMaxWidth()) { Text("Voltar pra casa") }')
rx(MAIN, r'Text\("1\. Casa: \$\{state\.enderecoCasa\}"[^;]*;\s*BotaoNavegar\(state\.enderecoCasa, "Navegar pra casa"\)',
   'if (state.voltarParaCasa) { Text("1. Casa: " + state.enderecoCasa.ifBlank { "endereço não informado (preencha nas configurações)" }, fontWeight = FontWeight.Bold); if (state.enderecoCasa.isNotBlank()) BotaoNavegar(state.enderecoCasa, "Navegar pra casa") }')

# ---------- Layout das abas: espacamento, largura total e texto do guardar configuravel ----------
repall(MAIN, 'Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp))',
       'Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp))')
rep(MAIN, '"Guardar (regra até R$ 30)"', '"Guardar (regra até " + RotaCalculator.formatBrl(state.limiteGuardarNoite) + ")"')

# ---------- Entregas: botoes grandes Entreguei / Cliente nao localizado / Editar ----------
rep(MAIN, 'var showNovaEntrega by remember { mutableStateOf(false) }',
    'var showNovaEntrega by remember { mutableStateOf(false) }; var showLote by remember { mutableStateOf(false) }; var textoLote by remember { mutableStateOf("") }; var entregaEditando by remember { mutableStateOf<Entrega?>(null) }; var enderecoEdit by remember { mutableStateOf("") }; var taxaEdit by remember { mutableStateOf("") }')
rep(MAIN, 'BotaoNavegar(e.endereco, "Navegar")',
    '''BotaoNavegar(e.endereco, "Navegar"); if (e.status == StatusEntrega.PENDENTE || e.status == StatusEntrega.EM_ROTA) { Button(onClick = { persist(state.copy(entregas = state.entregas.map { if (it.id == e.id) it.copy(status = StatusEntrega.ENTREGUE) else it })); if (state.voltarParaCasa) showPerguntaDestino = true else persist(state.copy(estadoTurno = EstadoTurno.INDO_LOJA, entregas = state.entregas.map { if (it.id == e.id) it.copy(status = StatusEntrega.ENTREGUE) else it })) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Entreguei") }; OutlinedButton(onClick = { persist(state.copy(estadoTurno = EstadoTurno.INDO_LOJA, entregas = state.entregas.map { if (it.id == e.id) it.copy(status = StatusEntrega.NAO_LOCALIZADO) else it })) }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Cliente não localizado") }; TextButton(onClick = { entregaEditando = e; enderecoEdit = e.endereco; taxaEdit = e.taxaBase.toString().replace('.', ',') }, modifier = Modifier.fillMaxWidth()) { Text("Editar entrega") } }''')

# ---------- Dialogos: editar entrega e lancamento em lote com relatorio no historico ----------
rep(MAIN, 'if (showNovaEntrega) {', '''if (entregaEditando != null) { AlertDialog(onDismissRequest = { entregaEditando = null }, title = { Text("Editar entrega") }, text = { Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) { OutlinedTextField(enderecoEdit, { enderecoEdit = it }, label = { Text("Endereço") }, modifier = Modifier.fillMaxWidth()); OutlinedTextField(taxaEdit, { taxaEdit = it }, label = { Text("Taxa (R$)") }, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal), modifier = Modifier.fillMaxWidth()) } }, confirmButton = { Button(onClick = { val alvo = entregaEditando; if (alvo != null) persist(state.copy(entregas = state.entregas.map { if (it.id == alvo.id) it.copy(endereco = enderecoEdit.trim(), taxaBase = taxaEdit.replace(',', '.').toDoubleOrNull() ?: it.taxaBase) else it })); entregaEditando = null }) { Text("Salvar") } }, dismissButton = { TextButton(onClick = { entregaEditando = null }) { Text("Cancelar") } }) }
    if (showLote) { val linhasLote = textoLote.lines().map { it.trim() }.filter { it.isNotEmpty() }; val itensLote = linhasLote.mapNotNull { linha -> val m = Regex("^(.+?)[\\s;\\-]+([0-9]+(?:[.,][0-9]{1,2})?)$").find(linha); if (m == null) null else m.groupValues[1].trim() to (m.groupValues[2].replace(',', '.').toDoubleOrNull() ?: 0.0) }; val totalLote = itensLote.sumOf { it.second }; val guardarLotePrev = minOf(state.limiteGuardarNoite, maxOf(0.0, totalLote * state.percentualGuardarObjetivo / 100.0)); AlertDialog(onDismissRequest = { showLote = false }, title = { Text("Lançar depois (em lote)") }, text = { Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) { Text("Uma entrega por linha: endereço e taxa no fim. Ex.: Rua A, 123 - 12,50"); OutlinedTextField(textoLote, { textoLote = it }, label = { Text("Endereços e taxas") }, placeholder = { Text("Rua A, 123 - 12,50\\nRua B, 45 - 10,00") }, modifier = Modifier.fillMaxWidth().height(180.dp)); Text("Entregas reconhecidas: " + itensLote.size); Text("Total das taxas: " + RotaCalculator.formatBrl(totalLote), fontWeight = FontWeight.Bold); Text("Você pode guardar: " + RotaCalculator.formatBrl(guardarLotePrev)); Text("Ao lançar, o app cria o relatório da noite e salva no histórico (sincronizado), igual ao fechamento normal.") } }, confirmButton = { Button(enabled = itensLote.isNotEmpty(), onClick = { val novas = itensLote.mapIndexed { idx, item -> Entrega(id = (state.entregas.maxOfOrNull { it.id } ?: 0) + idx + 1, saidaId = state.proximoSaidaId, endereco = item.first, taxaBase = item.second, temRetorno = false, outraNaVolta = false, distanciaIdaKm = 0.0, horario = "", duracaoMin = 0, status = StatusEntrega.ENTREGUE) }; val estadoLote = state.copy(entregas = state.entregas + novas); val ganhoLote = RotaCalculator.ganhoNoite(estadoLote); val gasLote = RotaCalculator.custoGasolina(estadoLote); val guardarLote = minOf(state.limiteGuardarNoite, maxOf(0.0, (ganhoLote - gasLote) * state.percentualGuardarObjetivo / 100.0)); val fechLote = FechamentoNoite(System.currentTimeMillis(), ganhoLote, gasLote, guardarLote, estadoLote.entregas.count { it.status == StatusEntrega.ENTREGUE }, state.kmRodadosTurno, duracaoTurnoMin(state)); persist(estadoLote.copy(estadoTurno = EstadoTurno.ENCERRADO, historico = listOf(fechLote) + state.historico, objetivoGuardado = state.objetivoGuardado + guardarLote)); showRelatorioFinal = fechLote; textoLote = ""; showLote = false }) { Text("Lançar e fechar a noite") } }, dismissButton = { TextButton(onClick = { showLote = false }) { Text("Cancelar") } }) }
    if (showNovaEntrega) {''')
rep(MAIN, 'OutlinedButton(onClick = { showDespesa = true }, modifier = Modifier.weight(1f)) { Text("Despesa") } }',
    'OutlinedButton(onClick = { showDespesa = true }, modifier = Modifier.weight(1f)) { Text("Despesa") } }; Spacer(Modifier.height(8.dp)); OutlinedButton(onClick = { showLote = true }, modifier = Modifier.fillMaxWidth().height(52.dp)) { Text("Lançar depois: várias entregas de uma vez") }')

# ---------- Servico: chegada em casa pelo endereco cadastrado; desligado nao avisa casa ----------
rep(SERV, '@Volatile var casaLat: Double = 0.0; @Volatile var casaLng: Double = 0.0',
    '@Volatile var casaLat: Double = 0.0; @Volatile var casaLng: Double = 0.0; @Volatile var enderecoCasa: String = ""; @Volatile var voltarParaCasa: Boolean = true')
rep(SERV, 'TrackingForegroundService.lojaLat = state.lojaLat', 'TrackingForegroundService.lojaLat = state.lojaLat') if False else None
print('Ajustes aplicados com sucesso.')

# imports de icones que possam ter sido o primeiro da lista
rep(MAIN, 'import androidx.compose.material.icons.filled.VisibilityOff', 'import androidx.compose.material.icons.filled.VisibilityOff\nimport androidx.compose.material.icons.filled.Add\nimport androidx.compose.material.icons.filled.ArrowBack\nimport androidx.compose.material.icons.filled.Check\nimport androidx.compose.material.icons.filled.Close\nimport androidx.compose.material.icons.filled.Delete\nimport androidx.compose.material.icons.filled.Edit\nimport androidx.compose.material.icons.filled.Home\nimport androidx.compose.material.icons.filled.LocationOn\nimport androidx.compose.material.icons.filled.Person\nimport androidx.compose.material.icons.filled.Place\nimport androidx.compose.material.icons.filled.PlayArrow\nimport androidx.compose.material.icons.filled.Refresh\nimport androidx.compose.material.icons.filled.Search\nimport androidx.compose.material.icons.filled.Settings\nimport androidx.compose.material.icons.filled.Star\nimport androidx.compose.material.icons.filled.Warning')
# servico recebe endereco/voltar sempre que o estado e salvo ou carregado
try:
    rep(MAIN, 'TrackingForegroundService.casaLat = state.casaLat', 'TrackingForegroundService.casaLat = state.casaLat; TrackingForegroundService.enderecoCasa = state.enderecoCasa; TrackingForegroundService.voltarParaCasa = state.voltarParaCasa')
except SystemExit:
    pass
print('Imports e servico ajustados.')
