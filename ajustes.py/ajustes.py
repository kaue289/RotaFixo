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
    t2, n = re.subn(padrao, lambda m: novo, t, count=count)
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
rep('put("esperaLojaMin", h.esperaLojaMin)', 'put("esperaLojaMin", h.esperaLojaMin).put("esperaClienteMin", f.esperaClienteMin)')
rep('x.getInt("esperaLojaMin")', 'x.getInt("esperaLojaMin"), esperaClienteMin = x.optInt("esperaClienteMin")')
rep('esperaLojaMin = (telemetria.esperaLojaSeg / 60).toInt(),', 'esperaLojaMin = (telemetria.esperaLojaSeg / 60).toInt(), esperaClienteMin = (state.entregas.sumOf { it.esperaClienteSegundos } / 60).toInt(),')
rep('resumoEntregas = state.entregas.joinToString("\n")', 'resumoEntregas = "Espera casa: ${(telemetria.esperaCasaSeg / 60)}min | Espera loja: ${(telemetria.esperaLojaSeg / 60)}min | Espera cliente: ${(state.entregas.sumOf { it.esperaClienteSegundos } / 60)}min\n" + state.entregas.joinToString("\n")')
rep('import android.os.Bundle', 'import android.os.Bundle\nimport android.content.Intent\nimport android.graphics.Paint\nimport android.graphics.pdf.PdfDocument\nimport androidx.core.content.FileProvider\nimport java.io.File\nimport java.io.FileOutputStream')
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
    val i = Intent(Intent.ACTION_SEND).apply { type = "text/plain"; putExtra(Intent.EXTRA_SUBJECT, "RotaFixo - Relatorio"); putExtra(Intent.EXTRA_TEXT, texto) }
    ctx.startActivity(Intent.createChooser(i, "Exportar texto"))
}
fun exportarPdfRF(ctx: android.content.Context, texto: String) {
    val doc = PdfDocument(); val paint = Paint().apply { textSize = 12f }
    val linhas = texto.lines(); var idx = 0; var pagina = 1
    while (idx < linhas.size || pagina == 1) {
        val page = doc.startPage(PdfDocument.PageInfo.Builder(595, 842, pagina).create())
        var y = 40f
        while (idx < linhas.size && y < 800f) { page.canvas.drawText(linhas[idx].take(95), 36f, y, paint); y += 16f; idx++ }
        doc.finishPage(page); pagina++
        if (idx >= linhas.size) break
    }
    val arq = File(ctx.cacheDir, "rotafixo-relatorio.pdf")
    FileOutputStream(arq).use { doc.writeTo(it) }; doc.close()
    val uri = FileProvider.getUriForFile(ctx, ctx.packageName + ".fileprovider", arq)
    val i = Intent(Intent.ACTION_SEND).apply { type = "application/pdf"; putExtra(Intent.EXTRA_STREAM, uri); addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) }
    ctx.startActivity(Intent.createChooser(i, "Exportar PDF"))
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
        OutlinedButton(onClick = { upd(e.copy(temRetorno = !it.temRetorno, retornoValor = state.valorRetorno)) }) { Text("Retorno") }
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
rep('DINHEIRO("Dinheiro", Icons.Default.AttachMoney),', 'DINHEIRO("Dinheiro", Icons.Default.AttachMoney),\n    RELATORIOS("Relatórios", Icons.Default.List),')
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
rep('AbaRF.MOTO -> {', RELATORIOS + 'AbaRF.MOTO -> {')
rep('entregas = state.entregas + entrega', 'entregas = listOf(entrega) + state.entregas')
rep('if (e.temRetorno) Text("Retorno (+R$ 2)", color = ColorsRF.Orange, fontSize = 11.sp)', 'AcoesEntregaRF(e, state) { persist(it) }')
rep('Text(if (proxima?.temRetorno == true) "Retorno ATIVO (+R$ 2)" else "Retorno (+R$ 2)", color = ColorsRF.Text)', 'Text("Retorno")')
rep('temRetorno = !it.temRetorno', 'temRetorno = !it.temRetorno, retornoValor = state.valorRetorno')
rep('Text("Retorno (+R$ 2)", color = ColorsRF.Muted)', 'Text("Retorno", color = ColorsRF.Muted)')
man = pathlib.Path('app/src/main/AndroidManifest.xml')
assert man.exists(), 'AndroidManifest nao encontrado'
mt = man.read_text(encoding='utf-8')
assert mt.count('</application>') == 1 and 'fileprovider' not in mt
provider = '<provider android:name="androidx.core.content.FileProvider" android:authorities="${applicationId}.fileprovider" android:exported="false" android:grantUriPermissions="true"><meta-data android:name="android.support.FILE_PROVIDER_PATHS" android:resource="@xml/file_paths" /></provider>\n    </application>'
man.write_text(mt.replace('</application>', provider), encoding='utf-8')
xml = pathlib.Path('app/src/main/res/xml/file_paths.xml')
xml.parent.mkdir(parents=True, exist_ok=True)
xml.write_text('<?xml version="1.0" encoding="utf-8"?>\n<paths><cache-path name="cache" path="." /></paths>\n', encoding='utf-8')
for trecho in ['ESPERANDO_CLIENTE', 'Exportar texto', 'Exportar PDF', 'Cliente apareceu', 'AcoesEntregaRF', 'listOf(entrega) + state.entregas', 'valorRetorno']:
    contem(trecho)
assert not any('Text("Dinheiro"' in p.read_text(encoding='utf-8') for p in arquivos()), 'titulo Dinheiro ainda existe'
print('AJUSTES OK - atualizacao completa aplicada')
rep('OutlinedTextField(value = forma, onValueChange = { forma = it }, label = { Text("Forma (Pix ou Dinheiro)") }, modifier = Modifier.fillMaxWidth())', 'Text("Forma do adiantamento")\n                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { listOf("Dinheiro", "Pix").forEach { op -> if (forma == op) Button(onClick = { forma = op }) { Text(op) } else OutlinedButton(onClick = { forma = op }) { Text(op) } } }')
contem('Forma do adiantamento')
print('ADIANTAMENTO FORMA OK')
