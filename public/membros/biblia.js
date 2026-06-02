// Bíblia Sagrada — leitor com sumário, busca e versículo do dia
(() => {
    "use strict";

    const $ = UIServico.$;
    const sessao = SessaoServico.exigirAutenticacao("membro");
    if (!sessao) return;

    // Topbar
    if (sessao.nomeIgreja) {
        const elIgreja = $("#topbarChurch");
        if (elIgreja) elIgreja.textContent = sessao.nomeIgreja;
    }
    UIServico.popularHeader(sessao);
    UIServico.configurarSidebar();
    UIServico.configurarLogout();

    // Estado
    let livrosPorTestamento = { antigo: [], novo: [] };
    let livroAtual = null;     // objeto livro selecionado
    let capituloAtual = null;  // numero atual
    let livroAberto = null;    // abreviacao do livro expandido no sumário
    let testamentoAtivo = "antigo";
    let fonteEscala = 1;

    const STORAGE_ULTIMA = "cf_biblia_ultima_leitura";
    const TAMANHO_MIN = 0.85;
    const TAMANHO_MAX = 1.5;

    // ===== Helpers =====
    function escapeHtml(s) {
        return String(s || "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");
    }

    function escapeRegex(s) {
        return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    }

    function debounce(fn, ms) {
        let t;
        return function (...args) {
            clearTimeout(t);
            t = setTimeout(() => fn.apply(this, args), ms);
        };
    }

    function salvarUltimaLeitura(abrev, capitulo) {
        try {
            localStorage.setItem(STORAGE_ULTIMA, JSON.stringify({ abrev, capitulo }));
        } catch {}
    }

    function obterUltimaLeitura() {
        try {
            const raw = localStorage.getItem(STORAGE_ULTIMA);
            return raw ? JSON.parse(raw) : null;
        } catch {
            return null;
        }
    }

    // ===== Sumário (lista de livros agrupados por testamento) =====
    async function carregarLivros() {
        try {
            const livros = await ApiServico.obterLivrosBiblia();
            livrosPorTestamento = {
                antigo: livros.filter(l => l.testamento === "antigo"),
                novo: livros.filter(l => l.testamento === "novo"),
            };
            renderizarLivros();
        } catch (err) {
            $("#listaLivros").innerHTML =
                `<div class="biblia-lista-vazio">Erro ao carregar livros: ${escapeHtml(err.message)}</div>`;
        }
    }

    function renderizarLivros() {
        const lista = livrosPorTestamento[testamentoAtivo] || [];
        if (!lista.length) {
            $("#listaLivros").innerHTML = `<div class="biblia-lista-vazio">Nenhum livro disponível.</div>`;
            return;
        }

        const html = lista.map(livro => {
            const aberto = livro.abreviacao === livroAberto;
            const capitulosHtml = Array.from({ length: livro.total_capitulos }, (_, i) => {
                const cap = i + 1;
                const ativo = (livroAtual && livroAtual.abreviacao === livro.abreviacao && capituloAtual === cap)
                    ? " ativo"
                    : "";
                return `<button class="biblia-cap-btn${ativo}" data-livro="${livro.abreviacao}" data-cap="${cap}" type="button">${cap}</button>`;
            }).join("");

            return `
                <div class="biblia-livro${aberto ? " aberto" : ""}" data-abrev="${livro.abreviacao}">
                    <button class="biblia-livro-header" type="button" data-toggle="${livro.abreviacao}">
                        <svg class="biblia-livro-arrow" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></svg>
                        <span class="biblia-livro-nome">${escapeHtml(livro.nome)}</span>
                        <span class="biblia-livro-total">${livro.total_capitulos}</span>
                    </button>
                    <div class="biblia-capitulos">${capitulosHtml}</div>
                </div>
            `;
        }).join("");

        $("#listaLivros").innerHTML = html;
    }

    // Click no header do livro: expande/recolhe
    $("#listaLivros").addEventListener("click", (e) => {
        const headerBtn = e.target.closest("[data-toggle]");
        if (headerBtn) {
            const abrev = headerBtn.dataset.toggle;
            livroAberto = (livroAberto === abrev) ? null : abrev;
            renderizarLivros();
            return;
        }

        const capBtn = e.target.closest(".biblia-cap-btn");
        if (capBtn) {
            const abrev = capBtn.dataset.livro;
            const cap = parseInt(capBtn.dataset.cap, 10);
            livroAberto = abrev;
            abrirCapitulo(abrev, cap);
            // Em mobile, fecha o aside após selecionar
            if (window.innerWidth <= 900) {
                const aside = $("#bibliaAside");
                if (aside) aside.classList.remove("aberta");
            }
        }
    });

    // Tabs Antigo / Novo
    document.querySelectorAll(".biblia-tab").forEach(tab => {
        tab.addEventListener("click", () => {
            document.querySelectorAll(".biblia-tab").forEach(t => t.classList.remove("ativa"));
            tab.classList.add("ativa");
            testamentoAtivo = tab.dataset.testamento;
            renderizarLivros();
        });
    });

    // Toggle do aside no mobile
    $("#bibliaAsideToggle").addEventListener("click", () => {
        const aside = $("#bibliaAside");
        const aberto = aside.classList.toggle("aberta");
        $("#bibliaAsideToggle").setAttribute("aria-expanded", aberto ? "true" : "false");
    });

    // ===== Abrir capítulo no leitor =====
    async function abrirCapitulo(abrev, capitulo) {
        $("#leitorVazio").style.display = "none";
        $("#leitorConteudo").style.display = "flex";
        $("#capituloTexto").innerHTML = `<div class="biblia-lista-loading">Carregando capítulo...</div>`;
        $("#livroNome").textContent = "";
        $("#capituloNumero").textContent = "";

        try {
            const dados = await ApiServico.obterCapituloBiblia(abrev, capitulo);
            livroAtual = dados.livro;
            capituloAtual = dados.capitulo;
            salvarUltimaLeitura(abrev, capitulo);

            $("#livroNome").textContent = dados.livro.nome;
            $("#capituloNumero").textContent = dados.capitulo;

            const html = dados.versiculos.map(v => `
                <p class="biblia-versiculo" data-versiculo="${v.versiculo}">
                    <span class="biblia-versiculo-numero">${v.versiculo}</span>
                    <span class="biblia-versiculo-texto">${escapeHtml(v.texto)}</span>
                </p>
            `).join("");
            $("#capituloTexto").innerHTML = html;

            // Navegação
            const btnAnt = $("#btnAnterior");
            const btnProx = $("#btnProximo");
            btnAnt.disabled = !dados.tem_anterior;
            btnProx.disabled = !dados.tem_proximo;
            $("#lblAnterior").textContent = dados.tem_anterior
                ? `${dados.livro.nome} ${dados.capitulo - 1}`
                : "Anterior";
            $("#lblProximo").textContent = dados.tem_proximo
                ? `${dados.livro.nome} ${dados.capitulo + 1}`
                : "Próximo";

            // Atualiza grade pra marcar capítulo ativo
            renderizarLivros();

            // Volta ao topo
            window.scrollTo({ top: 0, behavior: "smooth" });

            aplicarFonte();
        } catch (err) {
            $("#capituloTexto").innerHTML =
                `<div class="biblia-lista-vazio">Erro ao carregar: ${escapeHtml(err.message)}</div>`;
        }
    }

    // Navegação prev/next
    $("#btnAnterior").addEventListener("click", () => {
        if (!livroAtual || capituloAtual <= 1) return;
        abrirCapitulo(livroAtual.abreviacao, capituloAtual - 1);
    });

    $("#btnProximo").addEventListener("click", () => {
        if (!livroAtual || capituloAtual >= livroAtual.total_capitulos) return;
        abrirCapitulo(livroAtual.abreviacao, capituloAtual + 1);
    });

    // Atalhos de teclado
    document.addEventListener("keydown", (e) => {
        // Ignora se está digitando em campo de busca
        if (e.target.matches("input, textarea")) return;

        if (e.key === "ArrowLeft" && !$("#btnAnterior").disabled) {
            e.preventDefault();
            $("#btnAnterior").click();
        }
        if (e.key === "ArrowRight" && !$("#btnProximo").disabled) {
            e.preventDefault();
            $("#btnProximo").click();
        }
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
            e.preventDefault();
            abrirBusca();
        }
        if (e.key === "Escape" && $("#buscaOverlay").style.display !== "none") {
            fecharBusca();
        }
    });

    // ===== Click em versículo: copia "Livro Cap:Vers — texto" =====
    $("#capituloTexto").addEventListener("click", (e) => {
        const v = e.target.closest(".biblia-versiculo");
        if (!v || !livroAtual) return;
        const num = v.dataset.versiculo;
        const texto = v.querySelector(".biblia-versiculo-texto").textContent.trim();
        const ref = `${livroAtual.nome} ${capituloAtual}:${num}`;
        const completo = `"${texto}" — ${ref}`;
        if (navigator.clipboard) {
            navigator.clipboard.writeText(completo).then(() => {
                v.classList.add("copiado");
                setTimeout(() => v.classList.remove("copiado"), 600);
                UIServico.mostrarToast(`Versículo copiado: ${ref}`, "success");
            });
        }
    });

    // ===== Controles de fonte =====
    function aplicarFonte() {
        $("#capituloTexto").style.fontSize = (17 * fonteEscala) + "px";
    }
    $("#btnAumentarFonte").addEventListener("click", () => {
        if (fonteEscala >= TAMANHO_MAX) return;
        fonteEscala = Math.min(TAMANHO_MAX, fonteEscala + 0.1);
        aplicarFonte();
    });
    $("#btnDiminuirFonte").addEventListener("click", () => {
        if (fonteEscala <= TAMANHO_MIN) return;
        fonteEscala = Math.max(TAMANHO_MIN, fonteEscala - 0.1);
        aplicarFonte();
    });
    $("#btnImprimir").addEventListener("click", () => window.print());

    // ===== Busca (modal) =====
    const buscaDebounced = debounce(executarBusca, 350);

    function abrirBusca() {
        $("#buscaOverlay").style.display = "flex";
        $("#buscaResultados").innerHTML =
            `<p class="biblia-busca-dica">Digite pelo menos 2 caracteres para pesquisar nos 31 mil versículos da Bíblia.</p>`;
        setTimeout(() => $("#campoBuscaModal").focus(), 50);
        document.body.style.overflow = "hidden";
    }

    function fecharBusca() {
        $("#buscaOverlay").style.display = "none";
        $("#campoBuscaModal").value = "";
        document.body.style.overflow = "";
    }

    $("#btnAbrirBusca").addEventListener("click", abrirBusca);
    $("#btnFecharBusca").addEventListener("click", fecharBusca);
    $("#buscaOverlay").addEventListener("click", (e) => {
        if (e.target === $("#buscaOverlay")) fecharBusca();
    });

    $("#campoBuscaModal").addEventListener("input", (e) => {
        const termo = e.target.value.trim();
        if (termo.length < 2) {
            $("#buscaResultados").innerHTML =
                `<p class="biblia-busca-dica">Digite pelo menos 2 caracteres para pesquisar nos 31 mil versículos da Bíblia.</p>`;
            return;
        }
        buscaDebounced(termo);
    });

    async function executarBusca(termo) {
        $("#buscaResultados").innerHTML = `<p class="biblia-busca-loading">Buscando...</p>`;
        try {
            const resultados = await ApiServico.buscarBiblia(termo, { limite: 80 });
            if (!resultados.length) {
                $("#buscaResultados").innerHTML =
                    `<p class="biblia-busca-vazio">Nenhum versículo encontrado para "<strong>${escapeHtml(termo)}</strong>".</p>`;
                return;
            }

            const re = new RegExp(`(${escapeRegex(termo)})`, "gi");
            const html = resultados.map(r => {
                const texto = escapeHtml(r.texto).replace(re, "<mark>$1</mark>");
                return `
                    <button class="biblia-busca-resultado" type="button"
                            data-abrev="${escapeHtml(r.livro_abreviacao)}"
                            data-cap="${r.capitulo}"
                            data-vers="${r.versiculo}">
                        <span class="biblia-busca-ref">${escapeHtml(r.referencia)}</span>
                        <span class="biblia-busca-texto">${texto}</span>
                    </button>
                `;
            }).join("");

            $("#buscaResultados").innerHTML =
                html + `<div class="biblia-busca-rodape">${resultados.length} resultado${resultados.length > 1 ? "s" : ""}${resultados.length === 80 ? " (limite atingido — refine a busca)" : ""}</div>`;
        } catch (err) {
            $("#buscaResultados").innerHTML =
                `<p class="biblia-busca-vazio">Erro ao buscar: ${escapeHtml(err.message)}</p>`;
        }
    }

    // Click em resultado da busca: abre o capítulo e destaca o versículo
    $("#buscaResultados").addEventListener("click", async (e) => {
        const btn = e.target.closest(".biblia-busca-resultado");
        if (!btn) return;
        const abrev = btn.dataset.abrev;
        const cap = parseInt(btn.dataset.cap, 10);
        const vers = parseInt(btn.dataset.vers, 10);

        // Garante que o testamento certo esteja ativo no sumário
        const livro =
            (livrosPorTestamento.antigo.find(l => l.abreviacao === abrev)) ||
            (livrosPorTestamento.novo.find(l => l.abreviacao === abrev));
        if (livro) {
            testamentoAtivo = livro.testamento;
            document.querySelectorAll(".biblia-tab").forEach(t => {
                t.classList.toggle("ativa", t.dataset.testamento === testamentoAtivo);
            });
            livroAberto = abrev;
        }

        fecharBusca();
        await abrirCapitulo(abrev, cap);

        // Destaca o versículo encontrado
        setTimeout(() => {
            const alvo = document.querySelector(`.biblia-versiculo[data-versiculo="${vers}"]`);
            if (alvo) {
                alvo.classList.add("copiado");
                alvo.scrollIntoView({ behavior: "smooth", block: "center" });
                setTimeout(() => alvo.classList.remove("copiado"), 1800);
            }
        }, 200);
    });

    // ===== Versículo do dia =====
    async function carregarVersiculoDia() {
        try {
            const v = await ApiServico.obterVersiculoAleatorio();
            if (!v) return;
            $("#vdTexto").textContent = `"${v.texto}"`;
            $("#vdRef").textContent = v.referencia;
            $("#versiculoDia").style.display = "block";
            $("#btnVdAbrir").addEventListener("click", () => {
                abrirCapitulo(v.livro_abreviacao, v.capitulo);
            });
        } catch (err) {
            // silencioso — versículo do dia é decorativo
            console.warn("Versículo do dia indisponível:", err);
        }
    }

    // ===== Inicialização =====
    (async function init() {
        await carregarLivros();
        carregarVersiculoDia();

        // Restaura última leitura se houver, senão abre Gênesis 1
        const ultima = obterUltimaLeitura();
        if (ultima && ultima.abrev) {
            const livro =
                (livrosPorTestamento.antigo.find(l => l.abreviacao === ultima.abrev)) ||
                (livrosPorTestamento.novo.find(l => l.abreviacao === ultima.abrev));
            if (livro) {
                testamentoAtivo = livro.testamento;
                document.querySelectorAll(".biblia-tab").forEach(t => {
                    t.classList.toggle("ativa", t.dataset.testamento === testamentoAtivo);
                });
                livroAberto = ultima.abrev;
                renderizarLivros();
                abrirCapitulo(ultima.abrev, ultima.capitulo);
            }
        }
    })();
})();
