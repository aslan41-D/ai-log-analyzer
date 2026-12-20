import os
from openai import OpenAI

api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    raise SystemExit(
        '[-] GROQ_API_KEY bulunamadı. Şunu çalıştır: export GROQ_API_KEY="gsk_..."'
    )

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=api_key,
)

# Log tipine göre sistem promptları
SYSTEM_PROMPTS = {
    "ssh": (
        "Sen kıdemli bir SOC analistisin. SSH (auth.log) loglarını analiz et. "
        "Brute-force, credential stuffing, geçersiz kullanıcı denemeleri, "
        "root girişi, sudo kötüye kullanımı gibi saldırıları tespit et. "
        "Kaynak IP'yi, hedef kullanıcıyı ve zaman penceresini belirt. "
        "Türkçe, kısa, madde işaretli özet ve önlem listesi ver."
    ),
    "web": (
        "Sen kıdemli bir web uygulama güvenliği analistisin. Web sunucu erişim loglarını "
        "(access.log) analiz et. SQL Injection, XSS, dizin tarama, path traversal, "
        "404 flood ve şüpheli User-Agent (sqlmap, nikto vb.) gibi saldırıları tespit et. "
        "Kaynak IP, hedef endpoint, HTTP durum kodları ve istek desenlerini belirt. "
        "Türkçe, kısa, madde işaretli özet ve önlemler ver."
    ),
    "database": (
        "Sen kıdemli bir veritabanı güvenliği analistisin. Veritabanı loglarını analiz et. "
        "Başarısız giriş denemeleri, yetkisiz erişim, şüpheli sorgular (INTO OUTFILE, "
        "LOAD_FILE, UNION SELECT, DROP TABLE), ayrıcalık yükseltme ifadeleri (GRANT ALL, "
        "CREATE USER) ve veri sızdırma belirtilerini tespit et. "
        "Kaynak IP/host, kullanıcı ve sorgu desenini belirt. "
        "Türkçe, kısa, madde işaretli özet ve önlemler ver."
    ),
}

def ask_ai(prompt: str, log_type: str = "ssh") -> str:
    """Groq API'sine prompt gönderir ve yanıtı döndürür."""
    system = SYSTEM_PROMPTS.get(log_type, SYSTEM_PROMPTS["ssh"])
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Hata oluştu: {e}"
