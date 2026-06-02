// /igreja/mensagem-dia.js
(async function () {
    "use strict";

    var $ = UIServico.$;
    var esc = UIServico.escaparHtml;

    /* ===== Auth + UI ===== */
    var sessao = SessaoServico.exigirAutenticacao("igreja", "../index.html");
    if (!sessao) return;

    UIServico.configurarSidebar();
    UIServico.configurarLogout({ url: "../index.html" });
    UIServico.popularHeader(sessao);

    /* ===== Refs ===== */
    var formEl = $("#formMensagem");
    var textoEl = $("#msgTexto");
    var contadorEl = $("#msgContador");
    var fotoInput = $("#msgFoto");
    var uploadArea = $("#msgUploadArea");
    var preview = $("#msgPreview");
    var previewImg = $("#msgPreviewImg");
    var btnRemoverFoto = $("#msgRemoverFoto");
    var btnPublicar = $("#btnPublicar");
    var cardAtual = $("#cardAtual");
    var atualTexto = $("#atualTexto");
    var atualFoto = $("#atualFoto");
    var atualFotoWrap = $("#atualFotoWrap");
    var atualData = $("#atualData");
    var btnExcluirAtual = $("#btnExcluirAtual");
    var historicoLista = $("#historicoLista");
    var historicoContador = $("#historicoContador");

    /* ===== Estado ===== */
    var fotoSelecionada = null;
    var mensagemAtual = null;

    /* ===== Helpers ===== */
    function formatarData(iso) {
        if (!iso) return "";
        var d = new Date(iso);
        return d.toLocaleDateString("pt-BR", {
            day: "2-digit",
            month: "long",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        });
    }

    function formatarDataCurta(iso) {
        if (!iso) return "";
        var d = new Date(iso);
        return d.toLocaleDateString("pt-BR", { day: "2-digit", month: "short", year: "numeric" });
    }

    /**
     * Reduz a foto antes do upload para evitar arquivos gigantes.
     * Mantém aspect ratio, max-largura 1600px, qualidade JPEG 0.85.
     */
    async function comprimirImagem(file) {
        return new Promise(function (resolve, reject) {
            if (!file.type.startsWith("image/")) {
                return reject(new Error("Arquivo não é uma imagem"));
            }
            var reader = new FileReader();
            reader.onload = function (e) {
                var img = new Image();
                img.onload = function () {
                    var maxLargura = 1600;
                    var w = img.width, h = img.height;
                    if (w > maxLargura) {
                        h = Math.round(h * (maxLargura / w));
                        w = maxLargura;
                    }
                    var canvas = document.createElement("canvas");
                    canvas.width = w;
                    canvas.height = h;
                    var ctx = canvas.getContext("2d");
                    ctx.drawImage(img, 0, 0, w, h);
                    canvas.toBlob(function (blob) {
                        if (!blob) return reject(new Error("Falha ao processar imagem"));
                        // mantém o nome com extensão .jpg
                        var nome = (file.name || "foto").replace(/\.[^.]+$/, "") + ".jpg";
                        var arquivoFinal = new File([blob], nome, { type: "image/jpeg" });
                        resolve(arquivoFinal);
                    }, "image/jpeg", 0.85);
                };
                img.onerror = function () { reject(new Error("Imagem inválida")); };
                img.src = e.target.result;
            };
            reader.onerror = function () { reject(new Error("Falha ao ler arquivo")); };
            reader.readAsDataURL(file);
        });
    }

    /* ===== Upload UI ===== */
    fotoInput.addEventListener("change", async function () {
        var arquivo = fotoInput.files && fotoInput.files[0];
        if (!arquivo) return;
        if (arquivo.size > 5 * 1024 * 1024) {
            UIServico.mostrarToast("Foto muito grande (máx 5 MB)", "error");
            fotoInput.value = "";
            return;
        }
        try {
            fotoSelecionada = await comprimirImagem(arquivo);
            previewImg.src = URL.createObjectURL(fotoSelecionada);
            preview.style.display = "";
            uploadArea.style.display = "none";
        } catch (err) {
            UIServico.mostrarToast(err.message, "error");
        }
    });

    btnRemoverFoto.addEventListener("click", function () {
        fotoSelecionada = null;
        fotoInput.value = "";
        preview.style.display = "none";
        uploadArea.style.display = "";
    });

    /* ===== Contador ===== */
    function atualizarContador() {
        contadorEl.textContent = textoEl.value.length;
    }
    textoEl.addEventListener("input", atualizarContador);
    atualizarContador();

    /* ===== Publicar ===== */
    formEl.addEventListener("submit", async function (e) {
        e.preventDefault();
        var texto = textoEl.value.trim();
        if (!texto) {
            UIServico.mostrarToast("Escreva o texto da mensagem", "error");
            textoEl.focus();
            return;
        }
        btnPublicar.disabled = true;
        var labelOriginal = btnPublicar.querySelector("span").textContent;
        btnPublicar.querySelector("span").textContent = "Publicando...";

        try {
            var fotoUrl = null;
            var fotoPath = null;

            if (fotoSelecionada) {
                btnPublicar.querySelector("span").textContent = "Enviando foto...";
                var resultado = await RealtimeServico.uploadFotoMensagem(sessao.igrejaId, fotoSelecionada);
                fotoUrl = resultado.publicUrl;
                fotoPath = resultado.path;
            }

            btnPublicar.querySelector("span").textContent = "Salvando...";
            await ApiServico.criarMensagemDia(sessao.igrejaId, {
                texto: texto,
                fotoUrl: fotoUrl,
                fotoPath: fotoPath,
            });

            UIServico.mostrarToast("Mensagem publicada", "success");
            textoEl.value = "";
            atualizarContador();
            fotoSelecionada = null;
            fotoInput.value = "";
            preview.style.display = "none";
            uploadArea.style.display = "";

            await Promise.all([carregarAtual(), carregarHistorico()]);
        } catch (err) {
            console.error(err);
            UIServico.mostrarToast("Erro ao publicar: " + err.message, "error");
        } finally {
            btnPublicar.disabled = false;
            btnPublicar.querySelector("span").textContent = labelOriginal;
        }
    });

    /* ===== Atual ===== */
    function renderAtual(msg) {
        mensagemAtual = msg;
        if (!msg) {
            cardAtual.style.display = "none";
            return;
        }
        atualTexto.textContent = msg.texto || "";
        atualData.textContent = formatarData(msg.criado_em);
        if (msg.foto_url) {
            atualFoto.src = msg.foto_url;
            atualFotoWrap.style.display = "";
        } else {
            atualFotoWrap.style.display = "none";
        }
        cardAtual.style.display = "";
    }

    async function carregarAtual() {
        try {
            var msg = await ApiServico.obterMensagemDiaAtual(sessao.igrejaId);
            renderAtual(msg);
        } catch (err) {
            console.error("Erro ao carregar mensagem atual:", err);
        }
    }

    btnExcluirAtual.addEventListener("click", async function () {
        if (!mensagemAtual) return;
        if (!confirm("Excluir a mensagem ativa? Os fiéis param de ver imediatamente.")) return;
        try {
            await ApiServico.removerMensagemDia(mensagemAtual.id);
            UIServico.mostrarToast("Mensagem excluída", "success");
            await Promise.all([carregarAtual(), carregarHistorico()]);
        } catch (err) {
            UIServico.mostrarToast("Erro ao excluir: " + err.message, "error");
        }
    });

    /* ===== Histórico ===== */
    function renderHistorico(msgs) {
        historicoContador.textContent = msgs.length + (msgs.length === 1 ? " mensagem" : " mensagens");
        if (!msgs.length) {
            historicoLista.innerHTML = '<div class="msg-historico-vazio">Nenhuma mensagem publicada ainda.</div>';
            return;
        }
        historicoLista.innerHTML = msgs.map(function (m) {
            var thumb = m.foto_url
                ? '<img src="' + esc(m.foto_url) + '" alt="">'
                : '<div class="msg-historico-thumb-vazio"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg></div>';
            var tagAtiva = m.ativa ? '<span class="msg-historico-tag-ativa">Ativa</span>' : '';
            return (
                '<div class="msg-historico-item ' + (m.ativa ? 'ativa' : '') + '" data-id="' + m.id + '">' +
                    '<div class="msg-historico-thumb">' + thumb + '</div>' +
                    '<div class="msg-historico-info">' +
                        '<div class="msg-historico-texto">' + esc(m.texto || "") + '</div>' +
                        '<div class="msg-historico-meta">' + formatarDataCurta(m.criado_em) + ' ' + tagAtiva + '</div>' +
                    '</div>' +
                    '<div class="msg-historico-acoes">' +
                        '<button class="msg-icon-btn" data-acao="excluir" data-id="' + m.id + '" title="Excluir">' +
                            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-2 14a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2L5 6"/></svg>' +
                        '</button>' +
                    '</div>' +
                '</div>'
            );
        }).join("");

        // Vincula ações
        historicoLista.querySelectorAll('[data-acao="excluir"]').forEach(function (btn) {
            btn.addEventListener("click", async function () {
                var id = btn.getAttribute("data-id");
                if (!confirm("Excluir esta mensagem do histórico?")) return;
                try {
                    await ApiServico.removerMensagemDia(id);
                    UIServico.mostrarToast("Mensagem removida", "success");
                    await Promise.all([carregarAtual(), carregarHistorico()]);
                } catch (err) {
                    UIServico.mostrarToast("Erro: " + err.message, "error");
                }
            });
        });
    }

    async function carregarHistorico() {
        try {
            var msgs = await ApiServico.obterHistoricoMensagensDia(sessao.igrejaId, 50);
            renderHistorico(msgs || []);
        } catch (err) {
            historicoLista.innerHTML = '<div class="msg-historico-vazio">Erro ao carregar histórico.</div>';
            console.error(err);
        }
    }

    /* ===== Realtime: atualiza UI quando outra aba do pastor publica ===== */
    if (typeof RealtimeServico !== "undefined") {
        RealtimeServico.subscreverMensagemDia(sessao.igrejaId, function () {
            carregarAtual();
            carregarHistorico();
        });
    }

    /* ===== Inicialização ===== */
    await Promise.all([carregarAtual(), carregarHistorico()]);
})();
