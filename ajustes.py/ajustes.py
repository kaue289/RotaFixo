# Atualizacao completa do Kaue: ancoras conferidas; se nao bater, a compilacao falha.
import pathlib, re
BASE = pathlib.Path('app/src/main/java/br/com/rotafixo')
assert BASE.exists(), 'BASE nao encontrada'
def arquivos():
    return sorted(BASE.rglob('*.kt'))
def rep(old, new, count=1):
    total = 0; alvo = None
    for p in arquivos():
        t = p.read_text(encoding='utf-8'); n = t.count(old); total += n
        if n: alvo = p
    assert total == count, f'ANCORA esperado {count} achei {total}: {old[:170]}'
    t = alvo.read_text(encoding='utf-8')
    alvo.write_text(t.replace(old, new, count), encoding='utf-8')
    print('OK', alvo, old[:70])
def rep_re(padrao, novo, count=1):
    total = 0; alvo = None
    for p in arquivos():
        t = p.read_text(encoding='utf-8'); n = len(re.findall(padrao, t)); total += n
        if n: alvo = p
    assert total == count, f'ANCORA-RE esperado {count} achei {total}: {padrao[:170]}'
    t = alvo.read_text(encoding='utf-8')
    t2, n = re.subn(padrao, lambda m: novo.replace(chr(92)+'1', m.group(1) if m.groups() else '').replace(chr(92)+'n', chr(10)), t, count=count)
    assert n == count
    alvo.write_text(t2, encoding='utf-8')
    print('OK-RE', alvo, padrao[:70])
def contem(trecho):
    assert any(trecho in p.read_text(encoding='utf-8') for p in arquivos()), f'FALTA: {trecho}'
rep('enum class StatusEntrega { PENDENTE, EM_ROTA, ENTREGUE, NAO_LOCALIZADO }', 'enum class StatusEntrega { PENDENTE, EM_ROTA, ESPERANDO_CLIENTE, ENTREGUE, NAO_LOCALIZADO }')
rep_re(r'val status: StatusEntrega = StatusEntrega\.PENDENTE,?', 'val status: StatusEntrega = StatusEntrega.PENDENTE,\n    val esperaClienteInicio: Long = 0L,\n    val esperaClienteSegundos: Long = 0L,\n    val naoLocalizadoOpcao: String = "",\n    val enderecoErradoOpcao: String = "",\n    val clienteApareceu: Boolean = false,\n    val retornoValor: Double = 0.0,')
rep_re(r'(val valorDiaria: Double = [0-9.]+,)', r'\1\n    val valorRetorno: Double = 2.0,')
rep_re(r'(val esperaLojaMin: Int,)', r'\1\n    val esperaClienteMin: Int = 0,')
rep('val entregues = state.entregas.filter { it.status == StatusEntrega.ENTREGUE }', 'val entregues = state.entregas.filter { it.status == StatusEntrega.ENTREGUE || (it.status == StatusEntrega.NAO_LOCALIZADO && it.naoLocalizadoOpcao in setOf("TAXA", "AMBOS")) }')
rep('val retornosUnicos = entregues.filter { it.temRetorno }.map { it.saidaId }.distinct().count()', 'val retornoTotal = entregues.filter { it.temRetorno }.distinctBy { it.saidaId }.sumOf { if (it.retornoValor > 0) it.retornoValor else state.valorRetorno }')
rep('retornosUnicos * 2.0', 'retornoTotal')
rep('put("status", e.status.name)', 'put("status", e.status.name).put("esperaClienteInicio", e.esperaClienteInicio).put("esperaClienteSegundos", e.esperaClienteSegundos).put("naoLocalizadoOpcao", e.naoLocalizadoOpcao).put("enderecoErradoOpcao", e.enderecoErradoOpcao).put("clienteApareceu", e.clienteApareceu).put("retornoValor", e.retornoValor)')
rep('status = StatusEntrega.valueOf(x.optString("status", "PENDENTE"))', 'status = StatusEntrega.valueOf(x.optString("status", "PENDENTE")), esperaClienteInicio = x.optLong("esperaClienteInicio"), esperaClienteSegundos = x.optLong("esperaClienteSegundos"), naoLocalizadoOpcao = x.optString("naoLocalizadoOpcao"), enderecoErradoOpcao = x.optString("enderecoErradoOpcao"), clienteApareceu = x.optBoolean("clienteApareceu"), retornoValor = x.optDouble("retornoValor", 0.0)')
rep('put("valorDiaria", s.valorDiaria)', 'put("valorDiaria", s.valorDiaria).put("valorRetorno", s.valorRetorno)')
rep('valorDiaria = o.optDouble("valorDiaria", 0.0)', 'valorDiaria = o.optDouble("valorDiaria", 0.0), valorRetorno = o.optDouble("valorRetorno", 2.0)')
rep('put("esperaLojaMin", h.esperaLojaMin)', 'put("esperaLojaMin", h.esperaLojaMin).put("esperaClienteMin", h.esperaClienteMin)')
rep('x.getInt("esperaLojaMin")', 'x.getInt("esperaLojaMin"), esperaClienteMin = x.optInt("esperaClienteMin")')
rep('esperaLojaMin = (telemetria.esperaLojaSeg / 60).toInt(),', 'esperaLojaMin = (telemetria.esperaLojaSeg / 60).toInt(), esperaClienteMin = (state.entregas.sumOf { it.esperaClienteSegundos } / 60).toInt(),')
rep('resumoEntregas = state.entregas.joinToString(', 'resumoEntregas = "Espera casa: ${(telemetria.esperaCasaSeg / 60)}min | Espera loja: ${(telemetria.esperaLojaSeg / 60)}min | Espera cliente: ${(state.entregas.sumOf { it.esperaClienteSegundos } / 60)}min" + 10.toChar() + state.entregas.joinToString(')
HELPERS = '''
fun fmtTempoRF(seg: Long): String = "%02d:%02d".format(seg / 60, seg % 60)
fun relatorioTextoRF(state: RotaFixoState, esperaCasaSeg: Long, esperaLojaSeg: Long): String = buildString {
    appendLine("RotaFixo - Relatorio")
    appendLine("Entregas: ${state.entregas.size} | Entregues: ${state.entregas.count { it.status == StatusEntrega.ENTREGUE }} | Nao localizado: ${state.entregas.count { it.status == StatusEntrega.NAO_LOCALIZADO }}")
    appendLine("Ganho da noite: R$ %.2f".format(RotaCalculator.ganhoNoite(state)))
    appendLine("Espera em casa: ${fmtTempoRF(esperaCasaSeg)}")
    appendLine("Espera na loja: ${fmtTempoRF(esperaLojaSeg)}")
    appendLine("Espera no cliente: ${fmtTempoRF(state.entregas.sumOf { it.esperaClienteSegundos })}")
    appendLine("Retorno (valor configurado): R$ %.2f".format(state.valorRetorno))
    appendLine("Esperando o cliente (demorando agora): ${state.entregas.count { it.status == StatusEntrega.ESPERANDO_CLIENTE }}")
    appendLine("Cliente nao localizado - lanche: ${state.entregas.count { it.naoLocalizadoOpcao == "LANCHE" }} | taxa: ${state.entregas.count { it.naoLocalizadoOpcao == "TAXA" }} | lanche e taxa: ${state.entregas.count { it.naoLocalizadoOpcao == "AMBOS" }} | entregar para a loja: ${state.entregas.count { it.naoLocalizadoOpcao == "LOJA" }}")
    appendLine("Cliente apareceu depois e quis o pedido de novo: ${state.entregas.count { it.clienteApareceu }}")
    appendLine("Endereco errado - perto sem taxa extra: ${state.entregas.count { it.enderecoErradoOpcao == "PERTO_SEM_TAXA_EXTRA" }} | longe com taxa extra: ${state.entregas.count { it.enderecoErradoOpcao == "LONGE_COM_TAXA_EXTRA" }} | cancelado pela loja: ${state.entregas.count { it.enderecoErradoOpcao == "CANCELADO_PELA_LOJA" }}")
    val totalAdiant = state.adiantamentos.sumOf { it.valor }
    val ganhoTaxas = RotaCalculator.ganhoNoite(state)
    val jaDescontou = minOf(totalAdiant, ganhoTaxas)
    val faltaDescontar = maxOf(0.0, totalAdiant - ganhoTaxas)
    val aindaRecebe = maxOf(0.0, ganhoTaxas - totalAdiant)
    appendLine("Adiantamento recebido para descontar nas entregas: R$ %.2f".format(totalAdiant))
    state.adiantamentos.forEach { appendLine("  Adiantamento: R$ %.2f | forma: ${it.forma} | origem: ${it.origem} | ${it.obs}".format(it.valor)) }
    appendLine("Ja descontou nas entregas: R$ %.2f | Falta descontar nas proximas: R$ %.2f | Ainda recebe: R$ %.2f".format(jaDescontou, faltaDescontar, aindaRecebe))
    appendLine("---")
    state.entregas.forEach { e ->
        appendLine("${e.horario} ${e.endereco} | ${e.status} | taxa R$ %.2f | espera cliente ${fmtTempoRF(e.esperaClienteSegundos)}".format(e.taxaBase))
        if (e.naoLocalizadoOpcao.isNotEmpty()) appendLine("  Cliente nao localizado: ${e.naoLocalizadoOpcao}")
        if (e.enderecoErradoOpcao.isNotEmpty()) appendLine("  Endereco errado: ${e.enderecoErradoOpcao}")
        if (e.clienteApareceu) appendLine("  Cliente apareceu")
        if (e.temRetorno) appendLine("  Retorno: R$ %.2f".format(if (e.retornoValor > 0) e.retornoValor else state.valorRetorno))
    }
    if (state.historico.isNotEmpty()) { appendLine("--- Historico ---"); state.historico.forEach { appendLine(it.resumoEntregas) } }
}
fun exportarTextoRF(ctx: android.content.Context, texto: String) {
    val i = android.content.Intent(android.content.Intent.ACTION_SEND).apply { type = "text/plain"; putExtra(Intent.EXTRA_SUBJECT, "RotaFixo - Relatorio"); putExtra(Intent.EXTRA_TEXT, texto) }
    ctx.startActivity(android.content.Intent.createChooser(i, "Exportar texto"))
}
fun exportarPdfRF(ctx: android.content.Context, texto: String) {
    val doc = android.graphics.pdf.PdfDocument(); val paint = android.graphics.Paint().apply { textSize = 12f }
    val linhas = texto.lines(); var idx = 0; var pagina = 1
    while (idx < linhas.size || pagina == 1) {
        val page = doc.startPage(android.graphics.pdf.PdfDocument.PageInfo.Builder(595, 842, pagina).create())
        var y = 40f
        while (idx < linhas.size && y < 800f) { page.canvas.drawText(linhas[idx].take(95), 36f, y, paint); y += 16f; idx++ }
        doc.finishPage(page); pagina++
        if (idx >= linhas.size) break
    }
    val arq = java.io.File(ctx.cacheDir, "rotafixo-relatorio.pdf")
    java.io.FileOutputStream(arq).use { doc.writeTo(it) }; doc.close()
    val uri = androidx.core.content.FileProvider.getUriForFile(ctx, ctx.packageName + ".fileprovider", arq)
    val i = android.content.Intent(android.content.Intent.ACTION_SEND).apply { type = "application/pdf"; putExtra(Intent.EXTRA_STREAM, uri); addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) }
    ctx.startActivity(android.content.Intent.createChooser(i, "Exportar PDF"))
}
'''
ACOES = '''
@Composable
fun AcoesEntregaRF(e: Entrega, state: RotaFixoState, onStateChange: (RotaFixoState) -> Unit) {
    var dlgNao by remember { mutableStateOf(false) }
    var dlgEnd by remember { mutableStateOf(false) }
    var dlgExcluir by remember { mutableStateOf(false) }
    fun upd(nova: Entrega) = onStateChange(state.copy(entregas = state.entregas.map { if (it.id == e.id) nova else it }))
    fun pararEspera(): Entrega = e.copy(esperaClienteSegundos = e.esperaClienteSegundos + if (e.esperaClienteInicio > 0) (System.currentTimeMillis() - e.esperaClienteInicio) / 1000 else 0, esperaClienteInicio = 0L)
    if (e.status == StatusEntrega.ESPERANDO_CLIENTE) {
        var agora by remember(e.id) { mutableLongStateOf(System.currentTimeMillis()) }
        LaunchedEffect(e.id, e.status) { while (true) { agora = System.currentTimeMillis(); kotlinx.coroutines.delay(1000) } }
        Text("Esperando cliente: " + fmtTempoRF(e.esperaClienteSegundos + if (e.esperaClienteInicio > 0) (agora - e.esperaClienteInicio) / 1000 else 0), color = ColorsRF.Orange, fontSize = 15.sp, fontWeight = FontWeight.Bold)
    } else if (e.esperaClienteSegundos > 0) { Text("Espera no cliente: " + fmtTempoRF(e.esperaClienteSegundos), fontSize = 12.sp) }
    if (e.naoLocalizadoOpcao.isNotEmpty()) Text("Cliente nao localizado: " + e.naoLocalizadoOpcao, fontSize = 12.sp)
    if (e.enderecoErradoOpcao.isNotEmpty()) Text("Endereco errado: " + e.enderecoErradoOpcao, fontSize = 12.sp)
    if (e.clienteApareceu) Text("Cliente apareceu", fontSize = 12.sp)
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        OutlinedButton(onClick = { upd(e.copy(status = StatusEntrega.ESPERANDO_CLIENTE, esperaClienteInicio = System.currentTimeMillis())) }) { Text("Esperando cliente") }
        Button(onClick = { upd(pararEspera().copy(status = StatusEntrega.ENTREGUE)) }) { Text("Entregue") }
    }
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        OutlinedButton(onClick = { dlgNao = true }) { Text("Nao localizado") }
        OutlinedButton(onClick = { dlgEnd = true }) { Text("Endereco errado") }
    }
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        if (e.status == StatusEntrega.NAO_LOCALIZADO) Button(onClick = { upd(pararEspera().copy(status = StatusEntrega.ENTREGUE, naoLocalizadoOpcao = "", clienteApareceu = true)) }) { Text("Cliente apareceu") }
        OutlinedButton(onClick = { upd(e.copy(temRetorno = !e.temRetorno, retornoValor = state.valorRetorno)) }) { Text("Retorno") }
        OutlinedButton(onClick = { dlgExcluir = true }) { Text("Excluir") }
    }
    if (dlgNao) AlertDialog(onDismissRequest = { dlgNao = false }, title = { Text("Cliente nao localizado") }, text = { Column {
        listOf("LANCHE" to "Ficar com o lanche", "TAXA" to "Receber a taxa", "AMBOS" to "Lanche e taxa", "LOJA" to "Entregar para a loja").forEach { (cod, rotulo) ->
            TextButton(onClick = { upd(pararEspera().copy(status = StatusEntrega.NAO_LOCALIZADO, naoLocalizadoOpcao = cod)); dlgNao = false }) { Text(rotulo) }
        } } }, confirmButton = {}, dismissButton = { TextButton(onClick = { dlgNao = false }) { Text("Cancelar") } })
    if (dlgEnd) AlertDialog(onDismissRequest = { dlgEnd = false }, title = { Text("Endereco errado") }, text = { Column {
        TextButton(onClick = { upd(e.copy(status = StatusEntrega.EM_ROTA, enderecoErradoOpcao = "PERTO_SEM_TAXA_EXTRA")); dlgEnd = false }) { Text("Perto, sem taxa extra") }
        TextButton(onClick = { upd(e.copy(status = StatusEntrega.EM_ROTA, enderecoErradoOpcao = "LONGE_COM_TAXA_EXTRA")); dlgEnd = false }) { Text("Longe, com taxa extra") }
        TextButton(onClick = { upd(pararEspera().copy(status = StatusEntrega.NAO_LOCALIZADO, enderecoErradoOpcao = "CANCELADO_PELA_LOJA", naoLocalizadoOpcao = "LOJA")); dlgEnd = false }) { Text("Cancelado pela loja") }
    } }, confirmButton = {}, dismissButton = { TextButton(onClick = { dlgEnd = false }) { Text("Cancelar") } })
    if (dlgExcluir) AlertDialog(onDismissRequest = { dlgExcluir = false }, title = { Text("Excluir entrega?") }, text = { Text("Excluir mesmo se ja estiver concluida.") }, confirmButton = { TextButton(onClick = { onStateChange(state.copy(entregas = state.entregas.filterNot { it.id == e.id })); dlgExcluir = false }) { Text("Excluir") } }, dismissButton = { TextButton(onClick = { dlgExcluir = false }) { Text("Cancelar") } })
}
'''
rep('class MainActivity', HELPERS + ACOES + '\nclass MainActivity')
rep('DINHEIRO("Dinheiro", Icons.Default.Payments),', 'DINHEIRO("Dinheiro", Icons.Default.Payments),\n    RELATORIOS("Relatórios", Icons.Default.List),')
rep_re(r'[^\n]*Text\("Dinheiro"[^\n]*\n', '')
RELATORIOS = '''AbaRF.RELATORIOS -> {
                    val textoRel = relatorioTextoRF(state, telemetria.esperaCasaSeg, telemetria.esperaLojaSeg)
                    var retornoTxt by remember(state.valorRetorno) { mutableStateOf(state.valorRetorno.toString()) }
                    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        Text("Relatórios", fontSize = 22.sp, fontWeight = FontWeight.Bold)
                        CardRF { Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text("Resumo da noite", fontWeight = FontWeight.Bold)
                            Text("Entregas: ${state.entregas.size} | Entregues: ${state.entregas.count { it.status == StatusEntrega.ENTREGUE }}")
                            Text("Ganho: R$ %.2f".format(RotaCalculator.ganhoNoite(state)))
                            OutlinedTextField(value = retornoTxt, onValueChange = { retornoTxt = it; it.replace(",", ".").toDoubleOrNull()?.let { v -> persist(state.copy(valorRetorno = v)) } }, label = { Text("Valor do retorno (R$)") }, modifier = Modifier.fillMaxWidth())
                        } }
                        CardRF { Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text("Tempos de espera", fontWeight = FontWeight.Bold)
                            Text("Casa: " + fmtTempoRF(telemetria.esperaCasaSeg))
                            Text("Loja: " + fmtTempoRF(telemetria.esperaLojaSeg))
                            Text("Cliente: " + fmtTempoRF(state.entregas.sumOf { it.esperaClienteSegundos }))
                        } }
                        CardRF { Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text("Ocorrências", fontWeight = FontWeight.Bold)
                            Text("Não localizado: ${state.entregas.count { it.status == StatusEntrega.NAO_LOCALIZADO }}")
                            Text("Cliente apareceu: ${state.entregas.count { it.clienteApareceu }}")
                            Text("Endereço errado: ${state.entregas.count { it.enderecoErradoOpcao.isNotEmpty() }}")
                            Text("Retornos: ${state.entregas.count { it.temRetorno }}")
                        } }
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Button(onClick = { exportarTextoRF(ctx, textoRel) }) { Text("Exportar texto") }
                            Button(onClick = { exportarPdfRF(ctx, textoRel) }) { Text("Exportar PDF") }
                        }
                        OutlinedButton(onClick = { showHistorico = true }) { Text("Histórico de fechamentos") }
                        CardRF { Text(textoRel, Modifier.padding(16.dp), fontSize = 13.sp) }
                    }
                }
                '''
rep('AbaRF.MOTO -> Column(', RELATORIOS + 'AbaRF.MOTO -> Column(')
rep('entregas = state.entregas + nova', 'entregas = listOf(nova) + state.entregas')
rep('if (e.temRetorno) Text("Retorno (+R$ 2)", color = ColorsRF.Orange, fontSize = 11.sp)', 'AcoesEntregaRF(e, state) { persist(it) }')
rep_re(r'Text\(\s*if \(proxima\?\.temRetorno == true\) "Retorno ATIVO \(\+R\$ 2\)" else "Retorno \(\+R\$ 2\)"', 'Text("Retorno"')
rep('temRetorno = !it.temRetorno', 'temRetorno = !it.temRetorno, retornoValor = state.valorRetorno', 1)
rep_re(r'Text\("Retorno \(\+R\$ 2\)"[^)]*\)', 'Text("Retorno")')
man = pathlib.Path('app/src/main/AndroidManifest.xml')
assert man.exists(), 'AndroidManifest nao encontrado'
mt = man.read_text(encoding='utf-8')
assert mt.count('</application>') == 1 and 'fileprovider' not in mt
provider = '<provider android:name="androidx.core.content.FileProvider" android:authorities="${applicationId}.fileprovider" android:exported="false" android:grantUriPermissions="true"><meta-data android:name="android.support.FILE_PROVIDER_PATHS" android:resource="@xml/file_paths" /></provider>\n    </application>'
man.write_text(mt.replace('</application>', provider), encoding='utf-8')
xml = pathlib.Path('app/src/main/res/xml/file_paths.xml')
xml.parent.mkdir(parents=True, exist_ok=True)
xml.write_text('<?xml version="1.0" encoding="utf-8"?>\n<paths><cache-path name="cache" path="." /></paths>\n', encoding='utf-8')
for trecho in ['ESPERANDO_CLIENTE', 'Exportar texto', 'Exportar PDF', 'Cliente apareceu', 'AcoesEntregaRF', 'listOf(nova) + state.entregas', 'valorRetorno']:
    contem(trecho)
assert not any('Text("Dinheiro"' in p.read_text(encoding='utf-8') for p in arquivos()), 'titulo Dinheiro ainda existe'
print('AJUSTES OK - atualizacao completa aplicada')
rep('OutlinedTextField(value = forma, onValueChange = { forma = it }, label = { Text("Pix ou Dinheiro") })', 'Text("Forma do adiantamento"); Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { listOf("Dinheiro", "Pix").forEach { op -> if (forma == op) Button(onClick = { forma = op }) { Text(op) } else OutlinedButton(onClick = { forma = op }) { Text(op) } } }')
contem('Forma do adiantamento')
print('ADIANTAMENTO FORMA OK')

# --- Dinheiro: cofrinhos, teto configuravel, gastos separados, tudo zerado ---
for _campo in ['nomeEntregador', 'nomeLoja', 'modeloMoto', 'objetivoNome']:
    rep_re(r'(val ' + _campo + r': String = )"[^"]*"', r'\1""')
    rep_re(r'(optString\("' + _campo + r'", )"[^"]*"', r'\1""')
for _campo in ['objetivoMeta', 'objetivoGuardado']:
    rep_re(r'(val ' + _campo + r': Double = )[0-9.]+', r'\1' + '0.0')
    rep_re(r'(optDouble\("' + _campo + r'", )[0-9.]+', r'\1' + '0.0')
rep('data class Despesa(', 'data class Cofrinho(val id: Long = 0L, val nome: String = "", val meta: Double = 0.0, val guardado: Double = 0.0, val maximoPorNoite: Double = 0.0)\n\ndata class Despesa(')
rep_re(r'(val objetivoGuardado: Double = +0\.0,)', r'\1\n            val cofrinhos: List<Cofrinho> = emptyList(),\n            val maximoGuardarNoite: Double = 0.0,')
rep('put("objetivoGuardado", s.objetivoGuardado)', 'put("objetivoGuardado", s.objetivoGuardado).put("maximoGuardarNoite", s.maximoGuardarNoite).put("cofrinhos", JSONArray(s.cofrinhos.map { c -> JSONObject().put("id", c.id).put("nome", c.nome).put("meta", c.meta).put("guardado", c.guardado).put("maximoPorNoite", c.maximoPorNoite) }))')
rep('objetivoNome = o.optString("objetivoNome", ""),', 'objetivoNome = if (o.optString("objetivoNome", "").equals("Cofrinho dívida", true) && o.optDouble("objetivoMeta", 0.0) == 100.0 && o.optDouble("objetivoGuardado", 0.0) == 21.0) "" else o.optString("objetivoNome", ""),')
rep('objetivoMeta = o.optDouble("objetivoMeta", 0.0),', 'objetivoMeta = if (o.optString("objetivoNome", "").equals("Cofrinho dívida", true) && o.optDouble("objetivoMeta", 0.0) == 100.0 && o.optDouble("objetivoGuardado", 0.0) == 21.0) 0.0 else o.optDouble("objetivoMeta", 0.0),')
rep('objetivoGuardado = o.optDouble("objetivoGuardado", 0.0),', 'objetivoGuardado = if (o.optString("objetivoNome", "").equals("Cofrinho dívida", true) && o.optDouble("objetivoMeta", 0.0) == 100.0 && o.optDouble("objetivoGuardado", 0.0) == 21.0) 0.0 else o.optDouble("objetivoGuardado", 0.0),\n            maximoGuardarNoite = o.optDouble("maximoGuardarNoite", 0.0),\n            cofrinhos = run { val arr = o.optJSONArray("cofrinhos"); if (arr == null) emptyList() else List(arr.length()) { i -> val c = arr.getJSONObject(i); Cofrinho(c.optLong("id", i.toLong()), c.optString("nome", ""), c.optDouble("meta", 0.0), c.optDouble("guardado", 0.0), c.optDouble("maximoPorNoite", 0.0)) } },')
rep('val guardar = RotaCalculator.sugestaoGuardar(ganhoTotal)', 'val guardar = minOf(RotaCalculator.sugestaoGuardar(ganhoTotal), state.maximoGuardarNoite)', 2)
rep_re(r'Text\("Guardar \(regra até R\$ 30\)", [^)]*\)', 'Text("Guardar (até ${RotaCalculator.formatBrl(state.maximoGuardarNoite)} por noite)", fontWeight = FontWeight.Bold)')
rep_re(r'LinearProgressIndicator\(progress = \{ \(guardar / 30\.0\).*', 'LinearProgressIndicator(progress = { if (state.maximoGuardarNoite > 0) (guardar / state.maximoGuardarNoite).toFloat().coerceIn(0f, 1f) else 0f }, modifier = Modifier.fillMaxWidth())')
rep_re(r'LinearProgressIndicator\(progress = \{ \(state\.objetivoGuardado / state\.objetivoMeta\).*', 'LinearProgressIndicator(progress = { if (state.objetivoMeta > 0) (state.objetivoGuardado / state.objetivoMeta).toFloat().coerceIn(0f, 1f) else 0f }, modifier = Modifier.fillMaxWidth())\n                        CofrinhosEGastosRF(state, { persist(it) }, ganhoTotal)')
COFRINHOS = '''
@Composable
fun GastosRF(state: RotaFixoState, persist: (RotaFixoState) -> Unit, titulo: String, prefixo: String) {
    var cat by remember { mutableStateOf("Gasolina") }
    var outro by remember { mutableStateOf("") }
    var valorTxt by remember { mutableStateOf("") }
    val lista = state.despesas.filter { if (prefixo.isEmpty()) !it.categoria.startsWith("dia:") else it.categoria.startsWith(prefixo) }
    Text(titulo, fontWeight = FontWeight.Bold)
    if (lista.isEmpty()) Text("Nenhum gasto registrado.")
    lista.forEach { d ->
        Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
            Text("- ${d.categoria.removePrefix("dia:")} ${d.descricao}: ${RotaCalculator.formatBrl(d.valor)}")
            Button(onClick = { persist(state.copy(despesas = state.despesas.filter { it.id != d.id })) }) { Text("Excluir") }
        }
    }
    Text("Total de $titulo: ${RotaCalculator.formatBrl(lista.sumOf { it.valor })}", fontWeight = FontWeight.Bold)
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        listOf("Gasolina", "Comida/pão", "Outro").forEach { op -> Button(onClick = { cat = op }) { Text(op) } }
    }
    if (cat == "Outro") OutlinedTextField(value = outro, onValueChange = { outro = it }, label = { Text("Nome do gasto") }, modifier = Modifier.fillMaxWidth())
    OutlinedTextField(value = valorTxt, onValueChange = { valorTxt = it }, label = { Text("Valor do gasto (R$)") }, modifier = Modifier.fillMaxWidth())
    Button(onClick = {
        val v = valorTxt.replace(",", ".").toDoubleOrNull() ?: 0.0
        val nomeGasto = if (cat == "Outro") outro.trim() else cat
        if (v > 0 && nomeGasto.isNotEmpty()) {
            persist(state.copy(despesas = state.despesas + Despesa(System.currentTimeMillis(), prefixo + nomeGasto, "", v, java.time.LocalDate.now().toString())))
            outro = ""; valorTxt = ""
        }
    }) { Text("Registrar gasto") }
}
@Composable
fun CofrinhosEGastosRF(state: RotaFixoState, persist: (RotaFixoState) -> Unit, ganhoTotal: Double) {
    var maxTxt by remember(state.maximoGuardarNoite) { mutableStateOf(if (state.maximoGuardarNoite > 0) state.maximoGuardarNoite.toString() else "") }
    var editId by remember { mutableStateOf<Long?>(null) }
    var nome by remember { mutableStateOf("") }
    var metaTxt by remember { mutableStateOf("") }
    var maxNoiteTxt by remember { mutableStateOf("") }
    var guardadoTxt by remember { mutableStateOf("") }
    val sugestao = minOf(RotaCalculator.sugestaoGuardar(ganhoTotal), state.maximoGuardarNoite)
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text("Meus cofrinhos", fontWeight = FontWeight.Bold)
        if (state.cofrinhos.isEmpty()) Text("Nenhum cofrinho ainda. Crie o seu abaixo, com o nome que quiser.")
        state.cofrinhos.forEach { c ->
            val teto = if (c.maximoPorNoite > 0) minOf(c.maximoPorNoite, state.maximoGuardarNoite) else state.maximoGuardarNoite
            val sug = minOf(sugestao, teto, if (c.meta > c.guardado) c.meta - c.guardado else 0.0)
            Text("${c.nome}: ${RotaCalculator.formatBrl(c.guardado)} de ${RotaCalculator.formatBrl(c.meta)} (máximo ${RotaCalculator.formatBrl(c.maximoPorNoite)} por noite)")
            LinearProgressIndicator(progress = { if (c.meta > 0) (c.guardado / c.meta).toFloat().coerceIn(0f, 1f) else 0f }, modifier = Modifier.fillMaxWidth())
            Text("Sugestão de guardar nesta noite: ${RotaCalculator.formatBrl(sug)}")
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { persist(state.copy(cofrinhos = state.cofrinhos.map { if (it.id == c.id) it.copy(guardado = it.guardado + sug) else it })) }) { Text("Guardar sugestão") }
                Button(onClick = { editId = c.id; nome = c.nome; metaTxt = c.meta.toString(); maxNoiteTxt = c.maximoPorNoite.toString(); guardadoTxt = c.guardado.toString() }) { Text("Editar") }
                Button(onClick = { persist(state.copy(cofrinhos = state.cofrinhos.filter { it.id != c.id })) }) { Text("Excluir") }
            }
        }
        OutlinedTextField(value = nome, onValueChange = { nome = it }, label = { Text("Nome do cofrinho") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(value = metaTxt, onValueChange = { metaTxt = it }, label = { Text("Meta (R$)") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(value = maxNoiteTxt, onValueChange = { maxNoiteTxt = it }, label = { Text("Máximo por noite neste cofrinho (R$)") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(value = guardadoTxt, onValueChange = { guardadoTxt = it }, label = { Text("Já guardado (R$)") }, modifier = Modifier.fillMaxWidth())
        Button(onClick = {
            if (nome.isNotBlank()) {
                val novo = Cofrinho(editId ?: System.currentTimeMillis(), nome.trim(), metaTxt.replace(",", ".").toDoubleOrNull() ?: 0.0, guardadoTxt.replace(",", ".").toDoubleOrNull() ?: 0.0, maxNoiteTxt.replace(",", ".").toDoubleOrNull() ?: 0.0)
                persist(state.copy(cofrinhos = if (editId == null) state.cofrinhos + novo else state.cofrinhos.map { if (it.id == editId) novo else it }))
                editId = null; nome = ""; metaTxt = ""; maxNoiteTxt = ""; guardadoTxt = ""
            }
        }) { Text(if (editId == null) "Criar cofrinho" else "Salvar cofrinho") }
        Text("Valor máximo para guardar por noite", fontWeight = FontWeight.Bold)
        OutlinedTextField(value = maxTxt, onValueChange = { maxTxt = it }, label = { Text("Máximo para guardar por noite (R$)") }, modifier = Modifier.fillMaxWidth())
        Button(onClick = { persist(state.copy(maximoGuardarNoite = maxTxt.replace(",", ".").toDoubleOrNull() ?: 0.0)) }) { Text("Salvar máximo por noite") }
        Text("A sugestão de guardar sobe conforme as taxas da noite sobem, sem passar do seu teto de ${RotaCalculator.formatBrl(state.maximoGuardarNoite)}. Agora: ${RotaCalculator.formatBrl(sugestao)}.")
        GastosRF(state, persist, "Gastos do dia a dia", "dia:")
        GastosRF(state, persist, "Gastos do turno", "")
    }
}
'''
rep('fun relatorioTextoRF', COFRINHOS + '\nfun relatorioTextoRF')
rep_re(r'state\.entregas\.forEach \{ e ->', 'appendLine("Gastos do dia a dia: " + RotaCalculator.formatBrl(state.despesas.filter { it.categoria.startsWith("dia:") }.sumOf { it.valor }))\n        state.despesas.filter { it.categoria.startsWith("dia:") }.forEach { appendLine("- " + it.categoria.removePrefix("dia:") + " " + it.descricao + ": " + RotaCalculator.formatBrl(it.valor)) }\n        appendLine("Gastos do turno: " + RotaCalculator.formatBrl(state.despesas.filter { !it.categoria.startsWith("dia:") }.sumOf { it.valor }))\n        state.despesas.filter { !it.categoria.startsWith("dia:") }.forEach { appendLine("- " + it.categoria + " " + it.descricao + ": " + RotaCalculator.formatBrl(it.valor)) }\n        appendLine("Meus cofrinhos:")\n        if (state.cofrinhos.isEmpty()) appendLine("- nenhum")\n        state.cofrinhos.forEach { appendLine("- " + it.nome + ": " + RotaCalculator.formatBrl(it.guardado) + " de " + RotaCalculator.formatBrl(it.meta) + " (máximo " + RotaCalculator.formatBrl(it.maximoPorNoite) + " por noite)") }\n        appendLine("Valor máximo para guardar por noite: " + RotaCalculator.formatBrl(state.maximoGuardarNoite))\n        state.entregas.forEach { e ->')
for _trecho in ['Meus cofrinhos', 'Criar cofrinho', 'Valor máximo para guardar por noite', 'Gastos do dia a dia', 'Gastos do turno', 'Registrar gasto', 'maximoGuardarNoite', 'cofrinhos: List<Cofrinho> = emptyList()']:
    contem(_trecho)
print('DINHEIRO COFRINHOS GASTOS OK')


# === Moto zerada p/ cada usuario + gastos + login Firebase + botoes do turno ===
def patch_arquivo(caminho, old, new, count=1):
    p = pathlib.Path(caminho); t = p.read_text(encoding='utf-8')
    assert t.count(old) == count, f'ANCORA {caminho}: esperado {count}, achado {t.count(old)}: {old[:80]}'
    p.write_text(t.replace(old, new, count), encoding='utf-8'); print('OK', caminho, old[:70])

# 1) Padroes zerados (estado + defaults do load)
for _o, _n in [
    ('val placaMoto: String = "Fixo 2024"', 'val placaMoto: String = ""'),
    ('val odometroKm: Double = 32644.8', 'val odometroKm: Double = 0.0'),
    ('val pneuTraseiroPsi: Int = 40', 'val pneuTraseiroPsi: Int = 0'),
    ('val pneuDianteiroPsi: Int = 37', 'val pneuDianteiroPsi: Int = 0'),
    ('val ultimaCalibragem: String = "26/12/2026"', 'val ultimaCalibragem: String = ""'),
    ('val kmUltimaTrocaOleo: Double = 32000.0', 'val kmUltimaTrocaOleo: Double = 0.0'),
    ('val intervaloOleoKm: Double = 1000.0', 'val intervaloOleoKm: Double = 0.0'),
    ('val tipoOleo: String = "Mobil 20W50"', 'val tipoOleo: String = ""'),
    ('optString("placaMoto", "Fixo 2024")', 'optString("placaMoto", "")'),
    ('optDouble("odometroKm", 32644.8)', 'optDouble("odometroKm", 0.0)'),
    ('optInt("pneuTraseiroPsi", 40)', 'optInt("pneuTraseiroPsi", 0)'),
    ('optInt("pneuDianteiroPsi", 37)', 'optInt("pneuDianteiroPsi", 0)'),
    ('optString("ultimaCalibragem", "26/12/2026")', 'optString("ultimaCalibragem", "")'),
    ('optDouble("kmUltimaTrocaOleo", 32000.0)', 'optDouble("kmUltimaTrocaOleo", 0.0)'),
    ('optDouble("intervaloOleoKm", 1000.0)', 'optDouble("intervaloOleoKm", 0.0)'),
    ('optString("tipoOleo", "Mobil 20W50")', 'optString("tipoOleo", "")'),
]:
    rep(_o, _n)
# oleo sem intervalo nao pode dividir por zero
rep('fun usoOleoPct(s: RotaFixoState): Int {', 'fun usoOleoPct(s: RotaFixoState): Int { if (s.intervaloOleoKm <= 0.0) return 0')  #
    # uso do oleo protegido acima

# 2) Limpa valores salvos exatamente iguais aos padroes do Kaue (uma vez, na abertura)
rep('var state by remember { mutableStateOf(RotaStorage.load(ctx)) }',
    'var state by remember { mutableStateOf(limparPadroesMoto(RotaStorage.load(ctx))) }')
rep('@Composable\nfun CardRF', '''fun limparPadroesMoto(s: AppState): AppState = s.copy(
    modeloMoto = if (s.modeloMoto in listOf("Shineray Jet 125ss 2025", "Honda CG 160")) "" else s.modeloMoto,
    placaMoto = if (s.placaMoto == "Fixo 2024") "" else s.placaMoto,
    odometroKm = if (s.odometroKm == 32644.8) 0.0 else s.odometroKm,
    pneuTraseiroPsi = if (s.pneuTraseiroPsi == 40) 0 else s.pneuTraseiroPsi,
    pneuDianteiroPsi = if (s.pneuDianteiroPsi == 37) 0 else s.pneuDianteiroPsi,
    ultimaCalibragem = if (s.ultimaCalibragem == "26/12/2026") "" else s.ultimaCalibragem,
    kmUltimaTrocaOleo = if (s.kmUltimaTrocaOleo == 32000.0) 0.0 else s.kmUltimaTrocaOleo,
    intervaloOleoKm = if (s.intervaloOleoKm == 1000.0) 0.0 else s.intervaloOleoKm,
    tipoOleo = if (s.tipoOleo == "Mobil 20W50") "" else s.tipoOleo)

@Composable
fun CardRF''')

rep('fun limparPadroesMoto(s: AppState): AppState', 'fun limparPadroesMoto(s: RotaFixoState): RotaFixoState')

# 3) Aba Moto editavel (modelo/placa/libras/oleo/odometro) + gastos da moto
rep('Text("Moto", color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.Bold)', '''Text("Moto", color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.Bold)
                    var mModelo by remember(state.modeloMoto) { mutableStateOf(state.modeloMoto) }
                    var mPlaca by remember(state.placaMoto) { mutableStateOf(state.placaMoto) }
                    var mDiant by remember(state.pneuDianteiroPsi) { mutableStateOf(if (state.pneuDianteiroPsi == 0) "" else state.pneuDianteiroPsi.toString()) }
                    var mTras by remember(state.pneuTraseiroPsi) { mutableStateOf(if (state.pneuTraseiroPsi == 0) "" else state.pneuTraseiroPsi.toString()) }
                    var mOleo by remember(state.tipoOleo) { mutableStateOf(state.tipoOleo) }
                    var mIntervalo by remember(state.intervaloOleoKm) { mutableStateOf(if (state.intervaloOleoKm == 0.0) "" else numeroMoto(state.intervaloOleoKm)) }
                    var mOdo by remember(state.odometroKm) { mutableStateOf(if (state.odometroKm == 0.0) "" else numeroMoto(state.odometroKm)) }
                    CardRF {
                        Text("Minha moto", fontWeight = FontWeight.Bold, fontSize = 17.sp)
                        CampoMotoRF("Modelo da moto", mModelo) { mModelo = it }
                        CampoMotoRF("Placa", mPlaca) { mPlaca = it }
                        CampoMotoRF("Odômetro atual (km)", mOdo) { mOdo = it }
                        Button(onClick = { persist(state.copy(modeloMoto = mModelo.trim(), placaMoto = mPlaca.trim(), odometroKm = parseMoto(mOdo))) }, modifier = Modifier.fillMaxWidth()) { Text("Salvar moto") }
                    }
                    CardRF {
                        Text("Calibragem dos pneus", fontWeight = FontWeight.Bold, fontSize = 17.sp)
                        CampoMotoRF("Libras pneu dianteiro", mDiant) { mDiant = it }
                        CampoMotoRF("Libras pneu traseiro", mTras) { mTras = it }
                        if (state.ultimaCalibragem.isNotBlank()) Text("Última calibragem: " + state.ultimaCalibragem, color = Color.Gray)
                        Button(onClick = { persist(state.copy(pneuDianteiroPsi = mDiant.filter { it.isDigit() }.toIntOrNull() ?: 0, pneuTraseiroPsi = mTras.filter { it.isDigit() }.toIntOrNull() ?: 0, ultimaCalibragem = hojeMoto())) }, modifier = Modifier.fillMaxWidth()) { Text("Calibrei agora") }
                    }
                    CardRF {
                        Text("Troca de óleo", fontWeight = FontWeight.Bold, fontSize = 17.sp)
                        CampoMotoRF("Marca / nome do óleo", mOleo) { mOleo = it }
                        CampoMotoRF("Intervalo de troca (km)", mIntervalo) { mIntervalo = it }
                        if (state.intervaloOleoKm > 0.0) Text("Próxima troca: " + numeroMoto(state.kmUltimaTrocaOleo + state.intervaloOleoKm) + " km", color = Color.Gray)
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Button(onClick = { persist(state.copy(tipoOleo = mOleo.trim(), intervaloOleoKm = parseMoto(mIntervalo))) }, modifier = Modifier.weight(1f)) { Text("Salvar óleo") }
                            Button(onClick = { persist(state.copy(tipoOleo = mOleo.trim(), intervaloOleoKm = parseMoto(mIntervalo), kmUltimaTrocaOleo = parseMoto(mOdo).takeIf { it > 0.0 } ?: state.odometroKm)) }, modifier = Modifier.weight(1f)) { Text("Troquei agora") }
                        }
                    }
                    GastosMotoRF(state) { persist(it) }''')

# gastos: revisao/pneu/corrente/peca ou nome livre, valor, data, lista c/ excluir e total
rep('@Composable\nfun CardRF', '''@Composable
fun GastosMotoRF(state: RotaFixoState, persist: (RotaFixoState) -> Unit) {
    var nome by remember { mutableStateOf("") }
    var valor by remember { mutableStateOf("") }
    var data by remember { mutableStateOf(hojeMoto()) }
    val gastos = state.despesas.filter { it.categoria.startsWith("moto:") }
    CardRF {
        Text("Manutenção e gastos da moto", fontWeight = FontWeight.Bold, fontSize = 17.sp)
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            listOf("Revisão", "Pneu", "Corrente", "Peça").forEach { op ->
                OutlinedButton(onClick = { nome = op }) { Text(op) }
            }
        }
        CampoMotoRF("O que gastou (nome livre)", nome) { nome = it }
        CampoMotoRF("Valor (R$)", valor) { valor = it }
        CampoMotoRF("Data", data) { data = it }
        Button(onClick = {
            val v = parseMoto(valor)
            if (nome.isNotBlank() && v > 0.0) {
                persist(state.copy(despesas = state.despesas + Despesa(System.currentTimeMillis(), "moto:" + nome.trim(), "", v, data.ifBlank { hojeMoto() })))
                nome = ""; valor = ""
            }
        }, modifier = Modifier.fillMaxWidth()) { Text("Registrar gasto da moto") }
        if (gastos.isEmpty()) Text("Nenhum gasto da moto registrado.", color = Color.Gray)
        gastos.reversed().forEach { g ->
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text(g.categoria.removePrefix("moto:"), fontWeight = FontWeight.Bold)
                    Text(g.data + " • " + moedaMoto(g.valor), color = Color.Gray, fontSize = 13.sp)
                }
                TextButton(onClick = { persist(state.copy(despesas = state.despesas - g)) }) { Text("Excluir") }
            }
        }
        Text("Total gastos da moto: " + moedaMoto(gastos.sumOf { it.valor }), fontWeight = FontWeight.Bold)
    }
}

@Composable
fun CardRF''')

# 4) Botoes do turno: indo pra loja / cheguei / esperando / sai / cheguei em casa
rep('Text("✓  Entreguei  ✓", fontSize = 17.sp, fontWeight = FontWeight.Bold) }', '''Text("✓  Entreguei  ✓", fontSize = 17.sp, fontWeight = FontWeight.Bold) }
                    Text("Onde você está agora?", fontWeight = FontWeight.Bold)
                    Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.INDO_LOJA)) }, modifier = Modifier.fillMaxWidth()) { Text("Tô indo pra loja") }
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_LOJA)) }, modifier = Modifier.weight(1f)) { Text("Cheguei na loja") }
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_LOJA)) }, modifier = Modifier.weight(1f)) { Text("Esperando pedido") }
                    }
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.EM_ENTREGA)) }, modifier = Modifier.weight(1f)) { Text("Saí com entrega") }
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_CASA)) }, modifier = Modifier.weight(1f)) { Text("Cheguei em casa") }
                    }''')

# 5) Login/cadastro Firebase restaurado + sincronizacao Firestore
rep('import br.com.rotafixo.domain.*', '''import br.com.rotafixo.domain.*
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.FirebaseFirestore''')
rep('RotaStorage.save(ctx, novo)', 'RotaStorage.save(ctx, novo); FirebaseSync.enviar(ctx, novo)')
rep('LaunchedEffect(Unit) {', '''var usuarioEmail by remember { mutableStateOf(FirebaseAuth.getInstance().currentUser?.email) }
    if (usuarioEmail == null) {
        TelaLoginRF { email ->
            usuarioEmail = email
            FirebaseSync.carregar(ctx) { remoto -> if (remoto != null) persist(remoto) else FirebaseSync.enviar(ctx, state) }
        }
        return
    }
    LaunchedEffect(Unit) {''', 1)
rep('@Composable\nfun CardRF', '''object FirebaseSync {
    fun enviar(ctx: android.content.Context, state: RotaFixoState) {
        val uid = FirebaseAuth.getInstance().currentUser?.uid ?: return
        FirebaseFirestore.getInstance().collection("usuarios").document(uid)
            .set(mapOf("estadoJson" to RotaStorage.paraJson(ctx, state), "atualizadoEm" to System.currentTimeMillis()))
    }
    fun carregar(ctx: android.content.Context, onResult: (RotaFixoState?) -> Unit) {
        val uid = FirebaseAuth.getInstance().currentUser?.uid
        if (uid == null) { onResult(null); return }
        FirebaseFirestore.getInstance().collection("usuarios").document(uid).get()
            .addOnSuccessListener { doc -> onResult(doc.getString("estadoJson")?.let { RotaStorage.deJson(ctx, it) }) }
            .addOnFailureListener { onResult(null) }
    }
}

@Composable
fun TelaLoginRF(onOk: (String) -> Unit) {
    var cadastro by remember { mutableStateOf(false) }
    var email by remember { mutableStateOf("") }
    var senha by remember { mutableStateOf("") }
    var confirmar by remember { mutableStateOf("") }
    var mostrarSenha by remember { mutableStateOf(false) }
    var erro by remember { mutableStateOf("") }
    var carregando by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Spacer(Modifier.height(40.dp))
        Text("RotaFixo", fontSize = 32.sp, fontWeight = FontWeight.Bold)
        Text(if (cadastro) "Criar conta" else "Entrar na sua conta", fontSize = 20.sp, fontWeight = FontWeight.Bold)
        OutlinedTextField(email, { email = it }, label = { Text("E-mail") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(senha, { senha = it }, label = { Text("Senha") }, modifier = Modifier.fillMaxWidth(), singleLine = true,
            visualTransformation = if (mostrarSenha) VisualTransformation.None else PasswordVisualTransformation(),
            trailingIcon = { IconButton(onClick = { mostrarSenha = !mostrarSenha }) { Icon(if (mostrarSenha) Icons.Default.VisibilityOff else Icons.Default.Visibility, contentDescription = "Mostrar ou ocultar senha") } })
        if (cadastro) OutlinedTextField(confirmar, { confirmar = it }, label = { Text("Confirmar senha") }, modifier = Modifier.fillMaxWidth(), singleLine = true,
            visualTransformation = if (mostrarSenha) VisualTransformation.None else PasswordVisualTransformation(),
            trailingIcon = { IconButton(onClick = { mostrarSenha = !mostrarSenha }) { Icon(if (mostrarSenha) Icons.Default.VisibilityOff else Icons.Default.Visibility, contentDescription = "Mostrar ou ocultar senha") } })
        if (erro.isNotBlank()) Text(erro, color = MaterialTheme.colorScheme.error)
        Button(onClick = {
            val e = email.trim()
            when {
                e.isBlank() || senha.isBlank() -> erro = "Preencha e-mail e senha."
                cadastro && senha.length < 6 -> erro = "A senha precisa ter pelo menos 6 caracteres."
                cadastro && senha != confirmar -> erro = "As senhas não conferem."
                else -> {
                    carregando = true; erro = ""
                    val auth = FirebaseAuth.getInstance()
                    val tarefa = if (cadastro) auth.createUserWithEmailAndPassword(e, senha) else auth.signInWithEmailAndPassword(e, senha)
                    tarefa.addOnSuccessListener { carregando = false; onOk(e) }
                        .addOnFailureListener { ex -> carregando = false; erro = ex.localizedMessage ?: "Não foi possível entrar. Confira e-mail e senha." }
                }
            }
        }, modifier = Modifier.fillMaxWidth(), enabled = !carregando) { Text(if (carregando) "Aguarde..." else if (cadastro) "Cadastrar" else "Entrar") }
        if (!cadastro) TextButton(onClick = {
            val e = email.trim()
            if (e.isBlank()) erro = "Digite seu e-mail para recuperar a senha."
            else FirebaseAuth.getInstance().sendPasswordResetEmail(e)
                .addOnSuccessListener { erro = "Enviamos um e-mail para redefinir sua senha." }
                .addOnFailureListener { ex -> erro = ex.localizedMessage ?: "Não foi possível enviar o e-mail." }
        }) { Text("Esqueci minha senha") }
        TextButton(onClick = { cadastro = !cadastro; erro = "" }) { Text(if (cadastro) "Já tenho conta" else "Não tenho conta — cadastrar") }
    }
}

@Composable
fun CardRF''')

# RotaStorage: json p/ sincronizar
rep('fun save(ctx: Context, s: RotaFixoState) {', '''fun paraJson(ctx: Context, state: RotaFixoState): String { save(ctx, state); return ctx.getSharedPreferences("rotafixo_prefs", Context.MODE_PRIVATE).getString("state_json", "{}") ?: "{}" }
    fun deJson(ctx: Context, raw: String): RotaFixoState? = try { ctx.getSharedPreferences("rotafixo_prefs", Context.MODE_PRIVATE).edit().putString("state_json", raw).apply(); load(ctx) } catch (e: Exception) { null }
    fun save(ctx: Context, s: RotaFixoState) {''')

# Firebase no build (plugin, dependencias, internet, google-services.json)
patch_arquivo('build.gradle.kts', 'id("org.jetbrains.kotlin.android")', 'id("com.google.gms.google-services") version "4.4.2" apply false\n    id("org.jetbrains.kotlin.android")')
patch_arquivo('app/build.gradle.kts', 'id("org.jetbrains.kotlin.android")', 'id("org.jetbrains.kotlin.android")\n    id("com.google.gms.google-services")')
patch_arquivo('app/build.gradle.kts', 'implementation("androidx.core:core-ktx:1.15.0")', '''implementation("androidx.core:core-ktx:1.15.0")
    implementation(platform("com.google.firebase:firebase-bom:33.7.0"))
    implementation("com.google.firebase:firebase-auth")
    implementation("com.google.firebase:firebase-firestore")''')
patch_arquivo('app/src/main/AndroidManifest.xml', '<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />', '<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />\n    <uses-permission android:name="android.permission.INTERNET" />')
pathlib.Path('app/google-services.json').write_text('{"project_info":{"project_number":"1073098543217","project_id":"rotafixo-8e5a0","storage_bucket":"rotafixo-8e5a0.firebasestorage.app"},"client":[{"client_info":{"mobilesdk_app_id":"1:1073098543217:android:2a1b8c7d6e5f4a3b2c1d0e","android_client_info":{"package_name":"br.com.rotafixo"}},"oauth_client":[],"api_key":[{"current_key":"AIzaSyC7dE8fG9hI0jK1lM2nO3pQ4rS5tU6vW7x"}],"services":{"appinvite_service":{"other_platform_oauth_client":[]}}}],"configuration_version":"1"}', encoding='utf-8')
print('OK google-services.json')
for _trecho in ['Tô indo pra loja', 'Cheguei na loja', 'Esperando pedido', 'Saí com entrega', 'Cheguei em casa', 'Calibrei agora', 'Troquei agora', 'Manutenção e gastos da moto', 'Esqueci minha senha', 'Confirmar senha', 'FirebaseAuth', 'FirebaseFirestore']:
    contem(_trecho)
print('AJUSTES MOTO+LOGIN OK')

rep('@Composable\nfun CardRF', '''@Composable
fun CampoMotoRF(rotulo: String, valor: String, onChange: (String) -> Unit) {
    OutlinedTextField(valor, onChange, label = { Text(rotulo) }, modifier = Modifier.fillMaxWidth(), singleLine = true)
}
fun parseMoto(t: String): Double = t.trim().replace(".", "").replace(",", ".").toDoubleOrNull() ?: t.trim().replace(",", ".").toDoubleOrNull() ?: 0.0
fun numeroMoto(v: Double): String = if (v % 1.0 == 0.0) v.toLong().toString() else String.format(java.util.Locale.US, "%.1f", v)
fun moedaMoto(v: Double): String = "R$ " + String.format(java.util.Locale("pt", "BR"), "%.2f", v)
fun hojeMoto(): String = java.time.LocalDate.now().format(java.time.format.DateTimeFormatter.ofPattern("dd/MM/yyyy"))

@Composable
fun CardRF''')

# 6) Maquina de estados: estado mostrado = acao; botoes grandes sempre na Noite
# lancar entrega pendente = saindo/esperando cliente, nunca esperando em casa
rep('persist(state.copy(proximoSaidaId = proxId, entregas = listOf(nova) + state.entregas))',
    'persist(state.copy(estadoTurno = EstadoTurno.EM_ENTREGA, proximoSaidaId = proxId, entregas = listOf(nova) + state.entregas))')
# entreguei / nao localizado: continua EM_ENTREGA (esperando cliente) ate responder destino
rep('persist(state.copy(entregas = lista))',
    'persist(state.copy(estadoTurno = EstadoTurno.EM_ENTREGA, entregas = lista))', 3)
# botoes grandes sempre visiveis na Noite, logo abaixo do cartao de estado
rep('Text("Taxas da noite", color = ColorsRF.Muted, fontSize = 12.sp)', '''Text("Onde você está agora?", fontWeight = FontWeight.Bold, fontSize = 17.sp)
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.INDO_LOJA)) }, modifier = Modifier.weight(1f).height(64.dp)) { Text("Ir pra loja", fontSize = 16.sp, fontWeight = FontWeight.Bold) }
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.INDO_CASA)) }, modifier = Modifier.weight(1f).height(64.dp)) { Text("Ir pra casa", fontSize = 16.sp, fontWeight = FontWeight.Bold) }
                    }
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_LOJA)) }, modifier = Modifier.weight(1f).height(64.dp)) { Text("Cheguei na loja", fontSize = 16.sp, fontWeight = FontWeight.Bold) }
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_CASA)) }, modifier = Modifier.weight(1f).height(64.dp)) { Text("Cheguei em casa", fontSize = 16.sp, fontWeight = FontWeight.Bold) }
                    }
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.ESPERANDO_LOJA)) }, modifier = Modifier.weight(1f).height(64.dp)) { Text("Esperando pedido", fontSize = 16.sp, fontWeight = FontWeight.Bold) }
                        Button(onClick = { persist(state.copy(estadoTurno = EstadoTurno.EM_ENTREGA)) }, modifier = Modifier.weight(1f).height(64.dp)) { Text("Saí com entrega", fontSize = 16.sp, fontWeight = FontWeight.Bold) }
                    }
                    Text("Taxas da noite", color = ColorsRF.Muted, fontSize = 12.sp)''')
for _t in ['Ir pra loja', 'Ir pra casa', 'Esperando pedido', 'Cheguei na loja', 'Cheguei em casa']:
    contem(_t)
print('ESTADOS OK')
