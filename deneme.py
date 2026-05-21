from turinglab.tm_engine import SingleTapeTM

tm = SingleTapeTM.from_yaml("machines/unary_to_binary.yaml")
girdi = "11111"

print(f"--- {tm.name} Başlatılıyor (Girdi: {girdi}) ---")
result = tm.run(input_string=girdi, max_steps=1000, verbose=True)

print("\n--- ÇALIŞMA SONUCU ---")
print(f"Kabul Edildi mi?: {result.accepted} (Neden: {result.reason})")
print(f"Şeridin Son Hali: {result.final_tape}")
print(f"Toplam Adım Sayısı: {result.steps}")