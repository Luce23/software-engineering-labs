using System.Collections.Concurrent;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

Tutorial[] tutorials = [
    new(1, "Начало работы с продуктом", "Основы", 15),
    new(2, "Осваиваем дашборды", "Аналитика", 25),
    new(3, "Планирование командной работы", "Планирование", 20)
];
var requests = new ConcurrentDictionary<Guid, MaterialRequest>();

app.MapGet("/health", () => Results.Ok(new { status = "ok" }));
app.MapGet("/api/tutorials", () => Results.Ok(tutorials));
app.MapGet("/api/tutorials/{id:int}", IResult (int id) =>
    tutorials.FirstOrDefault(t => t.Id == id) is { } tutorial
        ? Results.Ok(tutorial)
        : Results.NotFound(new { error = "Учебник не найден" }));
app.MapGet("/api/recent", () => Results.Ok(tutorials.Take(2)));
app.MapPost("/api/material-requests", IResult (MaterialInput input) =>
{
    var topic = input.Topic?.Trim();
    if (string.IsNullOrEmpty(topic) || topic.Length > 200)
        return Results.BadRequest(new { error = "Тема должна содержать от 1 до 200 символов" });
    var request = new MaterialRequest(Guid.NewGuid(), topic, DateTimeOffset.UtcNow);
    requests[request.Id] = request;
    return Results.Created($"/api/material-requests/{request.Id}", request);
});
app.MapGet("/api/material-requests/{id:guid}", IResult (Guid id) =>
    requests.TryGetValue(id, out var request)
        ? Results.Ok(request)
        : Results.NotFound(new { error = "Заявка не найдена" }));

app.MapGet("/", () => Results.Content("""
<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Parts Unlimited Learning — учебный портал</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f7fa;color:#183447;font:16px/1.6 system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:56px 24px}header{background:#163647;color:white;padding:36px;border-radius:24px}
.eyebrow{color:#76dcd2;letter-spacing:2px;text-transform:uppercase;font-size:12px}h1{font-size:38px;line-height:1.2;margin:14px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}article,form{background:white;border:1px solid #dbe5eb;border-radius:18px;padding:24px}
button{background:#087f8c;color:white;border:0;border-radius:9px;padding:12px 18px;cursor:pointer}input{padding:12px;border:1px solid #b9cbd6;border-radius:9px;width:100%;margin:8px 0 14px}
.muted{color:#57707e}#message{min-height:24px}a{color:#087f8c}footer{margin-top:36px;font-size:13px;color:#57707e}
</style><main><header><span class="eyebrow">Software engineering lab</span>
<h1>Обучение продуктам</h1><p>Материалы, которые помогают команде освоить продукт и аналитику.</p>
</header><h2>Новые учебники</h2><section id="tutorials" class="grid" aria-live="polite"></section>
<h2>Запросить новый материал</h2><form id="request"><label for="topic">Тема учебника</label>
<input id="topic" name="topic" maxlength="200" required placeholder="Например, фильтры в дашбордах">
<button type="submit">Отправить заявку</button><p id="message" role="status"></p></form>
<footer>Учебная адаптация Azure DevOps → GitHub · Данные демонстрационные · Заявки хранятся в памяти до перезапуска.</footer>
<script>
async function load(){const res=await fetch('/api/tutorials');if(!res.ok)throw new Error('Ошибка загрузки');const data=await res.json();
for(const item of data){const card=document.createElement('article');const title=document.createElement('h3');title.textContent=item.title;
const desc=document.createElement('p');desc.className='muted';desc.textContent=`${item.category} · ${item.minutes} минут`;card.append(title,desc);document.querySelector('#tutorials').append(card)}}
load().catch(()=>{document.querySelector('#tutorials').textContent='Не удалось загрузить материалы.'});
document.querySelector('#request').addEventListener('submit',async e=>{e.preventDefault();const message=document.querySelector('#message');
try{const res=await fetch('/api/material-requests',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({topic:document.querySelector('#topic').value})});
const data=await res.json();if(!res.ok)throw new Error(data.error||'Ошибка отправки');message.textContent='Заявка принята: '+data.topic;e.target.reset()}
catch(error){message.textContent=error.message}});
</script></main></html>
""", "text/html; charset=utf-8"));

app.Run();

record Tutorial(int Id, string Title, string Category, int Minutes);
record MaterialInput(string? Topic);
record MaterialRequest(Guid Id, string Topic, DateTimeOffset CreatedAt);
