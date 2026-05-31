import json


def input_int(prompt, min_value=None, max_value=None):
    while True:
        try:
            value = int(input(prompt).strip())
            if min_value is not None and value < min_value:
                print(f"Lütfen en az {min_value} girin.")
                continue
            if max_value is not None and value > max_value:
                print(f"Lütfen en fazla {max_value} girin.")
                continue
            return value
        except ValueError:
            print("Lütfen geçerli bir sayı girin.")


def input_choice(prompt, choices):
    choices_display = "/".join(choices)
    while True:
        value = input(f"{prompt} ({choices_display}): ").strip().lower()
        if value in choices:
            return value
        print(f"Lütfen şu seçeneklerden birini girin: {choices_display}")


ODA_KAPASITELERI = {
    "standart": 15,
    "deluxe": 5,
    "suite": 3,
    "aile": 10,
}


def input_date(prompt):
    from datetime import datetime

    while True:
        value = input(prompt).strip()
        try:
            tarih = datetime.strptime(value, "%d/%m/%Y").date()
            return f"{tarih.day:02d}/{tarih.month:02d}/{tarih.year}"
        except ValueError:
            print("Lütfen tarihi GG/AA/YYYY formatında ve / ile ayırarak girin.")


def load_rezervasyonlar(dosya_adi="rezervasyonlar.json"):
    try:
        with open(dosya_adi, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def oda_durumlari(tarih, dosya_adi="rezervasyonlar.json"):
    sayac = {tur: 0 for tur in ODA_KAPASITELERI}
    for rezervasyon in load_rezervasyonlar(dosya_adi):
        if rezervasyon.get("tarih") == tarih:
            oda_turu = rezervasyon.get("oda_turu")
            if oda_turu in sayac:
                sayac[oda_turu] += 1
    return sayac


def input_tc(prompt):
    while True:
        value = input(prompt).strip()
        if value.isdigit() and len(value) == 11:
            return value
        print("TC kimlik numarası 11 haneli rakamlardan oluşmalıdır.")


def rezervasyon_al():
    print("=== Otel Rezervasyon Sistemi ===")
    while True:
        tarih = input_date("Rezervasyon tarihi (GG/AA/YYYY): ")
        mevcut_durum = oda_durumlari(tarih)

        print("\nOda türleri:")
        oda_turleri = ["standart", "deluxe", "suite", "aile"]
        for tur in oda_turleri:
            dolu = mevcut_durum.get(tur, 0)
            toplam = ODA_KAPASITELERI[tur]
            print(f"- {tur.title()} ({dolu}/{toplam} dolu)")

        uygun_turler = [tur for tur in oda_turleri if mevcut_durum.get(tur, 0) < ODA_KAPASITELERI[tur]]
        if not uygun_turler:
            print("Bu tarihte tüm oda türleri dolu. Lütfen başka bir tarih girin.\n")
            continue

        oda_turu = input_choice("Hangi oda türünü istiyorsunuz", uygun_turler)
        break

    ad = input("Adınız: ").strip().title()
    soyad = input("Soyadınız: ").strip().title()
    tc = input_tc("TC Kimlik No: ")
    yas = input_int("Yaşınız: ", min_value=18)
    yetiskin_sayisi = input_int("Kaç yetişkin olacak: ", min_value=0)
    cocuk_sayisi = input_int("Kaç çocuk olacak: ", min_value=0)

    kahvalti_var_mi = input_choice("Kahvaltı istiyor musunuz", ["evet", "hayir"])
    kahvalti_turu = None
    if kahvalti_var_mi == "evet":
        kahvalti_turu = input_choice("Kahvaltı oda mı yoksa açık büfe mi olsun", ["oda", "acik bufe", "açık büfe"])
        if kahvalti_turu == "açık büfe":
            kahvalti_turu = "acik bufe"

    rezervasyon = {
        "tarih": tarih,
        "isim": ad,
        "soyisim": soyad,
        "tc": tc,
        "yas": yas,
        "yetiskin_sayisi": yetiskin_sayisi,
        "cocuk_sayisi": cocuk_sayisi,
        "oda_turu": oda_turu,
        "kahvalti": kahvalti_var_mi,
        "kahvalti_turu": kahvalti_turu,
    }

    return rezervasyon


def dosyaya_kaydet(rezervasyon, dosya_adi="rezervasyonlar.json"):
    try:
        mevcut = []
        try:
            with open(dosya_adi, "r", encoding="utf-8") as f:
                mevcut = json.load(f)
        except FileNotFoundError:
            mevcut = []
        except json.JSONDecodeError:
            mevcut = []

        for kayit in mevcut:
            if kayit.get("tc") == rezervasyon["tc"] and kayit.get("tarih") == rezervasyon["tarih"]:
                return False, "Uyarı: Aynı TC ve tarihle zaten bir rezervasyon var."

        mevcut.append(rezervasyon)
        with open(dosya_adi, "w", encoding="utf-8") as f:
            json.dump(mevcut, f, ensure_ascii=False, indent=4)
        return True, f"Rezervasyon başarıyla kaydedildi: {dosya_adi}"
    except Exception as e:
        return False, f"Kaydetme sırasında bir hata oluştu: {e}"


def iptal_rezervasyon(dosya_adi="rezervasyonlar.json"):
    try:
        with open(dosya_adi, "r", encoding="utf-8") as f:
            mevcut = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        mevcut = []

    if not mevcut:
        return False, "Kayıtlı rezervasyon yok."

    tarih = input_date("İptal edilecek rezervasyon tarihi (GG/AA/YYYY): ")
    tc = input_tc("İptal edilecek kişinin TC Kimlik No: ")

    bulunan = None
    for i, kayit in enumerate(mevcut):
        if kayit.get("tc") == tc and kayit.get("tarih") == tarih:
            bulunan = i
            break

    if bulunan is None:
        return False, "Belirtilen TC ve tarih ile eşleşen rezervasyon bulunamadı."

    kayit = mevcut[bulunan]
    print("Bulunan rezervasyon:")
    for k, v in kayit.items():
        print(f"{k}: {v}")

    onay = input_choice("Bu rezervasyonu iptal etmek istediğinize emin misiniz", ["evet", "hayir"])
    if onay != "evet":
        return False, "İptal işlemi kullanıcı tarafından iptal edildi."

    del mevcut[bulunan]
    try:
        with open(dosya_adi, "w", encoding="utf-8") as f:
            json.dump(mevcut, f, ensure_ascii=False, indent=4)
        return True, "Rezervasyon başarıyla iptal edildi."
    except Exception as e:
        return False, f"İptal kaydı sırasında hata oluştu: {e}"


def goster_doluluk(dosya_adi="rezervasyonlar.json"):
    tarih = input_date("Doluluk durumunu görmek istediğiniz tarih (GG/AA/YYYY): ")
    durum = oda_durumlari(tarih, dosya_adi)
    print(f"\n{tarih} için doluluk durumu:")
    for tur, dolu in durum.items():
        toplam = ODA_KAPASITELERI.get(tur, "?")
        print(f"- {tur.title()}: {dolu}/{toplam} dolu")
    print("")


if __name__ == "__main__":
    while True:
        print("=== Otel Rezervasyon Sistemi ===")
        print("1) Rezervasyon yap")
        print("2) Doluluk durumu görüntüle")
        print("3) Rezervasyon iptal et")
        print("4) Çıkış")

        secim = input_int("Seçiminiz (1-4): ", min_value=1, max_value=4)

        if secim == 1:
            rezervasyon = rezervasyon_al()
            basarili, mesaj = dosyaya_kaydet(rezervasyon)
            print(f"\n{mesaj}")
            if basarili:
                print("\n=== Rezervasyon Özeti ===")
                for anahtar, deger in rezervasyon.items():
                    print(f"{anahtar}: {deger}")
        elif secim == 2:
            goster_doluluk()
        elif secim == 3:
            basarili, mesaj = iptal_rezervasyon()
            print(f"\n{mesaj}")
        else:
            print("Çıkış yapılıyor.")
            break
