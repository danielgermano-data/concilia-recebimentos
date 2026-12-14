using System.Text.Json;
using LiteDB;

if (args.Length != 3 || args[0] is not ("guardar" or "consultar") || string.IsNullOrWhiteSpace(args[2])) {
    Console.Error.WriteLine("Uso: historico guardar|consultar arquivo.db lote");
    return 2;
}

try {
    var lote = args[2];
    if (args[0] == "guardar") {
        using var input = System.Text.Json.JsonDocument.Parse(Console.In.ReadToEnd());
        var linhas = input.RootElement.GetProperty("linhas");
        if (linhas.ValueKind != JsonValueKind.Array) throw new FormatException("Lista de linhas inválida.");
        var pendencias = new BsonArray();
        var ids = new HashSet<string>();
        foreach (var linha in linhas.EnumerateArray()) {
            var id = linha.GetProperty("linha").GetString();
            var estado = linha.GetProperty("resultado").GetString();
            if (string.IsNullOrWhiteSpace(id) || !ids.Add(id) || estado is not ("revisar" or "conciliado"))
                throw new FormatException("Linha duplicada ou inválida.");
            if (estado == "revisar")
                pendencias.Add(new BsonDocument { ["linha"] = id, ["saldo"] = linha.GetProperty("saldo_a_receber").GetInt32() });
        }
        using var db = new LiteDatabase(args[1]);
        var lotes = db.GetCollection<BsonDocument>("lotes");
        lotes.Upsert(new BsonDocument { ["_id"] = lote, ["pendencias"] = pendencias });
        Console.WriteLine($"Lote {lote}: {pendencias.Count} pendências.");
    } else {
        using var db = new LiteDatabase(new ConnectionString { Filename = args[1], ReadOnly = true });
        var registro = db.GetCollection<BsonDocument>("lotes").FindById(lote);
        if (registro is null) { Console.Error.WriteLine("Lote não encontrado."); return 1; }
        Console.WriteLine(LiteDB.JsonSerializer.Serialize(registro));
    }
    return 0;
} catch (Exception e) when (e is JsonException or InvalidOperationException or KeyNotFoundException
                            or FormatException or IOException or LiteException) {
    Console.Error.WriteLine("Falha ao processar lote: " + e.Message);
    return 2;
}
