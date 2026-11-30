from schema import PaperRecord

with open("data/expected/rf_interpretation.json", encoding="utf-8") as f:
    text = f.read()

record = PaperRecord.model_validate_json(text)
print(record)