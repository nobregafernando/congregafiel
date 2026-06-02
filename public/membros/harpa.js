(async function () {
    "use strict";

    var $ = UIServico.$;
    var esc = UIServico.escaparHtml;

    /* ===== Autenticação ===== */
    var sessao = SessaoServico.exigirAutenticacao("membro", "../index.html");
    if (!sessao) return;

    /* ===== Sidebar / Topbar / Logout ===== */
    UIServico.configurarSidebar({ toggle: "#btnHamburger" });
    UIServico.configurarLogout({ seletor: "#btnSair", url: "../index.html" });
    UIServico.popularHeader(sessao, {
        nomeIgreja: "#topbarChurch",
        nomeUsuario: "#topbarName",
        avatar: "#topbarAvatar"
    });

    /* ===== Estado ===== */
    var indiceCompleto = [];           // [{numero, titulo}]
    var listaEl = $("#listaHinos");
    var campoBusca = $("#campoBusca");
    var leitorVazio = $("#leitorVazio");
    var leitorConteudo = $("#leitorConteudo");
    var hinoNumeroEl = $("#hinoNumero");
    var hinoTituloEl = $("#hinoTitulo");
    var hinoLetraEl = $("#hinoLetra");
    var bannerRefletindo = $("#bannerRefletindo");
    var bannerHinoTitulo = $("#bannerHinoTitulo");
    var tamanhoFonte = 17; // px
    var hinoRefletido = null;          // numero do hino que o pastor está refletindo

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
            var classe = "harpa-item";
            if (h.numero === hinoRefletido) classe += " refletido";
            return (
                '<div class="' + classe + '" data-numero="' + h.numero + '">' +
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

    function atualizarMarcaRefletido() {
        listaEl.querySelectorAll(".harpa-item").forEach(function (el) {
            var n = parseInt(el.getAttribute("data-numero"), 10);
            el.classList.toggle("refletido", n === hinoRefletido);
        });
    }

    function filtrarLocal(termo) {
        var t = normalizar(termo);
        if (!t) {
            renderListaItens(indiceCompleto);
            return;
        }
        // se for número, prioriza match exato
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
        // Busca no servidor (inclui letra completa)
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

        // Atualiza item ativo na lista
        listaEl.querySelectorAll(".harpa-item").forEach(function (el) {
            el.classList.toggle("ativo", parseInt(el.getAttribute("data-numero"), 10) === hino.numero);
        });

        // Hash para deep-link
        if (history.replaceState) {
            history.replaceState(null, "", "#" + hino.numero);
        }
    }

    async function abrirHino(numero) {
        try {
            var hino = await ApiServico.obterHino(numero);
            renderHino(hino);
            // Scroll suave em mobile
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
        // Filtro local imediato
        filtrarLocal(termo);
        // Após 350ms sem digitar, busca no servidor (inclui letras)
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
    // Quando o usuário escolhe um hino no mobile, fecha a lista para focar no leitor
    listaEl.addEventListener("click", function (e) {
        if (ehMobile() && e.target.closest(".harpa-item")) {
            setTimeout(fecharLista, 100);
        }
    });

    /* ===== Reflexão em tempo real ===== */
    function aplicarDestaque(registro) {
        // registro: {igreja_id, numero_hino, titulo_hino, atualizado_em} ou null
        if (registro && registro.numero_hino) {
            var jaEra = hinoRefletido === registro.numero_hino;
            hinoRefletido = registro.numero_hino;
            bannerHinoTitulo.textContent = "Nº " + registro.numero_hino + " — " + (registro.titulo_hino || "");
            bannerRefletindo.style.display = "";
            atualizarMarcaRefletido();
            // Auto-abre o hino para o fiel acompanhar (se não estiver já aberto)
            if (!jaEra) {
                abrirHino(registro.numero_hino);
            }
        } else {
            hinoRefletido = null;
            bannerRefletindo.style.display = "none";
            atualizarMarcaRefletido();
        }
    }

    function tratarEventoRealtime(evento) {
        if (evento.tipo === "DELETE") {
            aplicarDestaque(null);
        } else {
            // INSERT ou UPDATE
            aplicarDestaque(evento.registro);
        }
    }

    /* ===== Inicialização ===== */
    try {
        indiceCompleto = await ApiServico.obterIndiceHinos();

        // Carrega o destaque atual ANTES de renderizar para já marcar visualmente
        try {
            var destaqueAtual = await ApiServico.obterHinoDestaque(sessao.igrejaId);
            if (destaqueAtual && destaqueAtual.numero_hino) {
                aplicarDestaque(destaqueAtual);
            }
        } catch (_) { /* sem destaque, ok */ }

        renderListaItens(indiceCompleto);

        // Subscreve mudanças em tempo real (websocket)
        if (typeof RealtimeServico !== "undefined") {
            RealtimeServico.subscreverHinoDestaque(sessao.igrejaId, tratarEventoRealtime);
        }

        // Deep-link via hash (#123) — só abre se houver
        var hashNum = parseInt((location.hash || "").replace("#", ""), 10);
        if (hashNum >= 1 && hashNum <= 640) {
            abrirHino(hashNum);
        } else if (hinoRefletido) {
            // Sem hash mas com pastor refletindo: abre o hino refletido
            abrirHino(hinoRefletido);
        }
    } catch (err) {
        listaEl.innerHTML = '<div class="harpa-lista-vazio">Erro ao carregar hinos.</div>';
        UIServico.mostrarToast("Erro ao carregar a Harpa: " + err.message, "error");
    }
})();
