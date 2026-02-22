from __future__ import annotations

from potter_spells.potter_client import PotterClient
from potter_spells.repository import SpellRepository
from potter_spells.service import SpellService


def main() -> None:
    try:
        repo = SpellRepository()
        client = PotterClient()
        service = SpellService(repo, client)

        print("Syncing API -> DB...")
        saved = service.sync_api_to_db(limit=10)
        print("Saved from API:", saved)
 
        spells = repo.get_all()
        print(f"DB rows: {len(spells)}")
        for s in spells[:10]:
            print(s)

    except Exception as e:
        # Błędy krytyczne: DB / API / konfiguracja
        print("❌ Błąd podczas synchronizacji danych:")
        print(e)
        return

    # --- EDYCJA PRZEZ UŻYTKOWNIKA ---

    try:
        idx_str = input("Podaj index zaklęcia do edycji: ").strip()
        if not idx_str:
            print("❌ Index jest wymagany.")
            return

        idx = int(idx_str)

    except ValueError:
        print("❌ Index musi być liczbą całkowitą.")
        return

    try:
        category = input("Podaj category: ").strip()

        fav_str = input("Favourite? (t/n): ").strip().lower()

        if fav_str in ("t", "tak", "y", "yes", "1"):
            favourite = True
        elif fav_str in ("n", "nie", "2"):
            favourite = False
        else:
            raise ValueError("❌ Niepoprawny input")

        updated = service.update_user_fields(idx, category, favourite)

        if updated == 0:
            print("⚠️ Nie znaleziono rekordu o takim index.")
            return

        print("✅ Zapisano zmiany. Rekord po edycji:")
        print(repo.get_one(idx))

    except ValueError as e:
        # Błędy walidacji biznesowej (np. pusta category)
        print("❌ Błąd danych wejściowych:")
        print(e)

    except Exception as e:
        # Wszystko inne (np. DB padło w trakcie)
        print("❌ Nieoczekiwany błąd podczas zapisu:")
        print(e)


if __name__ == "__main__":
    main()
