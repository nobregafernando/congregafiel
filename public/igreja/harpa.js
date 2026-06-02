// /igreja/harpa.js
(async function () {
    "use strict";

    var $ = UIServico.$;
    var esc = UIServico.escaparHtml;

    /* ===== Autenticação ===== */
    var sessao = SessaoServico.exigirAutenticacao("igreja", "../index.html");
    if (!sessao) return;

    /* ===== Sidebar / Topbar / Logout ===== */
    UIServico.configurarSidebar();
    UIServico.configurarLogout({ url: "../index.html" });
    UIServico.popularHeader(sessao);

    /* ===== Estado ===== */
    var indiceCompleto = [];
    var listaEl = $("#listaHinos");
    var campoBusca = $("#campoBusca");
    var leitorVazio = $("#leitorVazio");
    var leitorConteudo = $("#leitorConteudo");
    var hinoNumeroEl = $("#hinoNumero");
    var hinoTituloEl = $("#hinoTitulo");
    var hinoLetraEl = $("#hinoLetra");
    var tamanhoFonte = 17;
    var hinoAtual = null;            // {numero, titulo, ...}
    var hinoRefletido = null;         // numero do hino atualmente refletido
    var btnRefletir = $("#btnRefletir");
    var refletindoStatus = $("#refletindoStatus");
    var btnPararReflexao = $("#btnPararReflexao");

    /* ===== Helpers ===== */
    function normalizar(t) {
        return (t || "")
            .toString()
            .toLowerCase()
            .normalize("NFD")
            .replace(/[̀-ͯ]/g, "");
    }

    function renderListaItens(itens) {
        if (!itens.length) {
            listaEl.innerHTML = '<div class="harpa-lista-vazio">Nenhum hino encontrado</div>';
            return;
        }
        var html = itens.map(function (h) {
            return (
                '<div class="harpa-item" data-numero="' + h.numero + '">' +
                    '<span class="harpa-item-numero">' + h.numero + '</span>' +
                    '<span class="harpa-item-titulo">' + esc(h.titulo) + '</span>' +
                '</div>'
            );
        }).join("");
        listaEl.innerHTML = html;
        listaEl.querySelectorAll(".harpa-item").forEach(function (el) {
            el.addEventListener("click", function () {
                var n = parseInt(el.getAttribute("data-numero"), 10);
                abrirHino(n);
            });
        });
    }

    function filtrarLocal(termo) {
        var t = normalizar(termo);
        if (!t) {
            renderListaItens(indiceCompleto);
            return;
        }
        if (/^\d+$/.test(t)) {
            var num = parseInt(t, 10);
            var direto = indiceCompleto.filter(function (h) { return String(h.numero).startsWith(t); });
            renderListaItens(direto.length ? direto : indiceCompleto.filter(function (h) { return h.numero === num; }));
            return;
        }
        var resultado = indiceCompleto.filter(function (h) {
            return normalizar(h.titulo).indexOf(t) !== -1;
        });
        renderListaItens(resultado);
    }

    async function buscarServidor(termo) {
        try {
            var dados = await ApiServico.buscarHinos(termo, 50);
            if (!dados.length) {
                renderListaItens([]);
                return;
            }
            renderListaItens(dados.map(function (h) {
                return { numero: h.numero, titulo: h.titulo };
            }));
        } catch (err) {
            UIServico.mostrarToast("Erro na busca: " + err.message, "error");
        }
    }

    function renderHino(hino) {
        hinoNumeroEl.textContent = "Nº " + hino.numero;
        hinoTituloEl.textContent = hino.titulo;

        var partes = [];
        var versos = hino.versos || {};
        var chaves = Object.keys(versos).sort(function (a, b) {
            return parseInt(a, 10) - parseInt(b, 10);
        });

        var coroHtml = "";
        if (hino.coro) {
            coroHtml = (
                '<div class="harpa-coro">' +
                    '<span class="harpa-coro-rotulo">Coro</span>' +
                    esc(hino.coro).replace(/&lt;br&gt;/g, "<br>") +
                '</div>'
            );
        }

        chaves.forEach(function (k) {
            var letraVerso = esc(versos[k]).replace(/&lt;br&gt;/g, "<br>");
            partes.push(
                '<div class="harpa-verso">' +
                    '<span class="harpa-verso-numero">' + k + '.</span>' +
                    letraVerso +
                '</div>'
            );
            if (coroHtml) partes.push(coroHtml);
        });

        if (!chaves.length && coroHtml) {
            partes.push(coroHtml);
        }

        hinoLetraEl.innerHTML = partes.join("");
        leitorVazio.style.display = "none";
        leitorConteudo.style.display = "";

        listaEl.querySelectorAll(".harpa-item").forEach(function (el) {
            el.classList.toggle("ativo", parseInt(el.getAttribute("data-numero"), 10) === hino.numero);
        });

        if (history.replaceState) {
            history.replaceState(null, "", "#" + hino.numero);
        }

        hinoAtual = hino;
        atualizarBotaoRefletir();
    }

    /* ===== Refletir para os fiéis (Realtime) ===== */
    function atualizarBotaoRefletir() {
        if (!hinoAtual) return;
        var ehAtual = hinoRefletido === hinoAtual.numero;
        if (ehAtual) {
            btnRefletir.style.display = "none";
            refletindoStatus.style.display = "";
        } else {
            btnRefletir.style.display = "";
            refletindoStatus.style.display = "none";
        }
    }

    async function refletirHino() {
        if (!hinoAtual) return;
        btnRefletir.disabled = true;
        try {
            await ApiServico.definirHinoDestaque(sessao.igrejaId, hinoAtual.numero);
            hinoRefletido = hinoAtual.numero;
            atualizarBotaoRefletir();
            UIServico.mostrarToast("Hino " + hinoAtual.numero + " refletindo para os fiéis", "success");
        } catch (err) {
            UIServico.mostrarToast("Erro ao refletir: " + err.message, "error");
        } finally {
            btnRefletir.disabled = false;
        }
    }

    async function pararReflexao() {
        try {
            await ApiServico.removerHinoDestaque(sessao.igrejaId);
            hinoRefletido = null;
            atualizarBotaoRefletir();
            UIServico.mostrarToast("Reflexão encerrada", "success");
        } catch (err) {
            UIServico.mostrarToast("Erro ao parar: " + err.message, "error");
        }
    }

    btnRefletir.addEventListener("click", refletirHino);
    btnPararReflexao.addEventListener("click", pararReflexao);

    async function abrirHino(numero) {
        try {
            var hino = await ApiServico.obterHino(numero);
            renderHino(hino);
            if (window.innerWidth < 900) {
                $("#leitor").scrollIntoView({ behavior: "smooth", block: "start" });
            }
        } catch (err) {
            UIServico.mostrarToast("Erro ao abrir hino: " + err.message, "error");
        }
    }

    /* ===== Busca com debounce ===== */
    var timerBusca = null;
    campoBusca.addEventListener("input", function () {
        clearTimeout(timerBusca);
        var termo = campoBusca.value.trim();
        filtrarLocal(termo);
        if (termo.length >= 3 && !/^\d+$/.test(termo)) {
            timerBusca = setTimeout(function () { buscarServidor(termo); }, 350);
        }
    });

    /* ===== Controles de fonte ===== */
    function aplicarFonte() {
        hinoLetraEl.style.fontSize = tamanhoFonte + "px";
    }
    $("#btnAumentarFonte").addEventListener("click", function () {
        if (tamanhoFonte < 28) { tamanhoFonte += 2; aplicarFonte(); }
    });
    $("#btnDiminuirFonte").addEventListener("click", function () {
        if (tamanhoFonte > 12) { tamanhoFonte -= 2; aplicarFonte(); }
    });
    $("#btnImprimir").addEventListener("click", function () { window.print(); });

    /* ===== Toggle da lista (mobile) ===== */
    var asideEl = $("#harpaAside");
    var asideToggleEl = $("#harpaAsideToggle");
    function ehMobile() { return window.matchMedia("(max-width: 900px)").matches; }
    function fecharLista() {
        asideEl.classList.remove("aberta");
        asideToggleEl.setAttribute("aria-expanded", "false");
    }
    function abrirLista() {
        asideEl.classList.add("aberta");
        asideToggleEl.setAttribute("aria-expanded", "true");
    }
    asideToggleEl.addEventListener("click", function () {
        if (asideEl.classList.contains("aberta")) fecharLista();
        else abrirLista();
    });
    listaEl.addEventListener("click", function (e) {
        if (ehMobile() && e.target.closest(".harpa-item")) {
            setTimeout(fecharLista, 100);
        }
    });

    /* ===== Inicialização ===== */
    try {
        indiceCompleto = await ApiServico.obterIndiceHinos();
        renderListaItens(indiceCompleto);

        // Carrega o hino atualmente em destaque (caso o pastor recarregue a página)
        try {
            var destaque = await ApiServico.obterHinoDestaque(sessao.igrejaId);
            if (destaque && destaque.numero_hino) {
                hinoRefletido = destaque.numero_hino;
            }
        } catch (_) { /* sem destaque, ok */ }

        var hashNum = parseInt((location.hash || "").replace("#", ""), 10);
        if (hashNum >= 1 && hashNum <= 640) {
            abrirHino(hashNum);
        } else if (hinoRefletido) {
            // Se há um hino refletido, abre ele para o pastor ver o estado
            abrirHino(hinoRefletido);
        }
    } catch (err) {
        listaEl.innerHTML = '<div class="harpa-lista-vazio">Erro ao carregar hinos.</div>';
        UIServico.mostrarToast("Erro ao carregar a Harpa: " + err.message, "error");
    }
})();
