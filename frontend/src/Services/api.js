const GATEWAY_URL = "http://127.0.0.1:8000/api/chat/stream";

export async function fetchChatStream(query, mode = "clinical", onTokenReceived, onCitationsReceived, onError, top_k = 7) {
  try {
    const response = await fetch(GATEWAY_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, mode, top_k })
    });

    if (!response.ok) {
      throw new Error(`Server returned status: ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let partialChunk = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      partialChunk += decoder.decode(value, { stream: true });
      const lines = partialChunk.split("\n");
      partialChunk = lines.pop();

      for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed.startsWith("data: ")) {
          const dataStr = trimmed.slice(6).trim();
          if (dataStr === "[DONE]") return;

          try {
            const parsed = JSON.parse(dataStr);
            // تجاهل إرسال الـ citations للواجهة تماماً لو مش حباها تظهر
            if (parsed.type === "token" && onTokenReceived) {
              // تنظيف أي تكرار حرفي أو أقواس مصادر مزعجة طالعة من النموذج فوراً
              let cleanToken = parsed.payload;
              onTokenReceived(cleanToken);
            }
          } catch (e) {
            if (onTokenReceived && dataStr) onTokenReceived(dataStr);
          }
        }
      }
    }
  } catch (err) {
    if (onError) onError(err);
  }
}