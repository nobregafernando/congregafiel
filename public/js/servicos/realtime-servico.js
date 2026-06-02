// Serviço de Realtime — wrapper sobre o cliente Supabase
// Conecta ao Postgres do Supabase via WebSocket para receber eventos
// de mudança em tempo real (INSERT/UPDATE/DELETE).
const RealtimeServico = (() => {
  "use strict";

  // Chaves públicas — anon key é segura para o frontend
  // (RLS no Supabase protege os dados; service_role só fica no backend)
  const SUPABASE_URL = "https://wrhcwejbvbxjymnhiywy.supabase.co";
  const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6IndyaGN3ZWpidmJ4anltbmhpeXd5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzI1Nzg3MDMsImV4cCI6MjA4ODE1NDcwM30.7P--rZhwI56SCHkoY2WWINnJ4CbzIVb07k993-PFXfA";

  let _client = null;
  let _authClient = null;

  function obterCliente() {
    if (_client) return _client;
    if (typeof window.supabase === "undefined") {
      console.error("[Realtime] Supabase JS não carregado — confira o script CDN");
      return null;
    }
    _client = window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
      realtime: { params: { eventsPerSecond: 5 } },
    });
    return _client;
  }

  // Cliente autenticado: usa o JWT da sessão para passar nas policies de Storage/RLS
  function obterClienteAutenticado() {
    if (typeof window.supabase === "undefined") return null;
    const sessao = JSON.parse(localStorage.getItem("cf_sessao") || "null");
    const token = sessao && sessao.accessToken ? sessao.accessToken : null;
    if (!token) {
      console.warn("[Realtime] sessão sem accessToken — uploads autenticados não vão funcionar");
    }
    // Recria toda vez para evitar cache de JWT velho entre logins
    _authClient = window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
      global: token ? { headers: { Authorization: "Bearer " + token } } : {},
      auth: { persistSession: false, autoRefreshToken: false },
    });
    return _authClient;
  }

  /**
   * Subscreve mudanças na tabela `hino_em_destaque` para uma igreja.
   * Retorna um objeto channel; chame channel.unsubscribe() para encerrar.
   *
   * @param {string} igrejaId UUID da igreja
   * @param {function} aoMudar callback recebe ({tipo: 'INSERT'|'UPDATE'|'DELETE', registro: {...}|null})
   */
  function subscreverHinoDestaque(igrejaId, aoMudar) {
    const cliente = obterCliente();
    if (!cliente) return null;

    const canal = cliente
      .channel("harpa-destaque-" + igrejaId)
      .on(
        "postgres_changes",
        {
          event: "*",
          schema: "public",
          table: "hino_em_destaque",
          filter: "igreja_id=eq." + igrejaId,
        },
        (payload) => {
          const tipo = payload.eventType; // 'INSERT' | 'UPDATE' | 'DELETE'
          const registro = tipo === "DELETE" ? null : payload.new;
          try {
            aoMudar({ tipo: tipo, registro: registro });
          } catch (err) {
            console.error("[Realtime] erro no callback:", err);
          }
        }
      )
      .subscribe((status) => {
        if (status === "SUBSCRIBED") {
          console.log("[Realtime] inscrito em hino_em_destaque para igreja", igrejaId);
        } else if (status === "CHANNEL_ERROR" || status === "TIMED_OUT") {
          console.warn("[Realtime] status:", status);
        }
      });

    return canal;
  }

  /**
   * Subscreve mudanças na tabela `mensagens_dia` para uma igreja.
   */
  function subscreverMensagemDia(igrejaId, aoMudar) {
    const cliente = obterCliente();
    if (!cliente) return null;

    const canal = cliente
      .channel("mensagem-dia-" + igrejaId)
      .on(
        "postgres_changes",
        {
          event: "*",
          schema: "public",
          table: "mensagens_dia",
          filter: "igreja_id=eq." + igrejaId,
        },
        (payload) => {
          try {
            aoMudar({
              tipo: payload.eventType,
              registro: payload.eventType === "DELETE" ? null : payload.new,
              antigo: payload.old || null,
            });
          } catch (err) {
            console.error("[Realtime] erro no callback:", err);
          }
        }
      )
      .subscribe();

    return canal;
  }

  /**
   * Upload de foto para o bucket `mensagens-dia`.
   * Requer JWT do pastor (auth.uid() = igreja_id).
   * Retorna { path, publicUrl } ou throw.
   */
  async function uploadFotoMensagem(igrejaId, file) {
    const cliente = obterClienteAutenticado();
    if (!cliente) throw new Error("Supabase JS não disponível");

    const ext = (file.name.split(".").pop() || "jpg").toLowerCase();
    const nomeArquivo = Date.now() + "-" + Math.random().toString(36).slice(2, 8) + "." + ext;
    const path = igrejaId + "/" + nomeArquivo;

    const { data, error } = await cliente.storage
      .from("mensagens-dia")
      .upload(path, file, {
        cacheControl: "3600",
        upsert: false,
        contentType: file.type || "image/jpeg",
      });

    if (error) throw new Error("Falha no upload: " + error.message);

    const { data: pub } = cliente.storage.from("mensagens-dia").getPublicUrl(data.path);
    return { path: data.path, publicUrl: pub.publicUrl };
  }

  return {
    obterCliente: obterCliente,
    obterClienteAutenticado: obterClienteAutenticado,
    subscreverHinoDestaque: subscreverHinoDestaque,
    subscreverMensagemDia: subscreverMensagemDia,
    uploadFotoMensagem: uploadFotoMensagem,
  };
})();
