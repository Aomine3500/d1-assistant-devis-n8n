"""Nettoie un export JSON de workflow n8n avant publication sur GitHub.
 
Usage :  python nettoyer_export.py entree.json sortie.json
 
Remplace les identifiants personnels (documents Google, Chat ID Telegram,
adresses e-mail, credentials, webhooks, instance) par des valeurs d'exemple.
Le fichier d'entrée n'est jamais modifié.
"""
import json
import re
import sys
 
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ID_GOOGLE = re.compile(r"/d/[A-Za-z0-9_-]{20,}")
EMAILS_OK = ("mail.example", "exemple.com", "example.com")
 
 
def email_exemple(m):
    adresse = m.group(0)
    if adresse.endswith(EMAILS_OK):
        return adresse
    return "devis@exemple.com" if "+devis" in adresse else "test@exemple.com"
 
 
def nettoyer_texte(s):
    s = EMAIL.sub(email_exemple, s)
    return ID_GOOGLE.sub("/d/VOTRE_ID_GOOGLE", s)
 
 
def nettoyer(obj, cle=None):
    if isinstance(obj, dict):
        if obj.get("__rl"):                       # sélecteur de document / feuille / fichier
            obj = dict(obj)
            if obj.get("mode") in ("list", "id", "url") and not str(obj.get("value", "")).startswith("="):
                obj["value"] = f"VOTRE_{(cle or 'ID').upper()}"
            obj.pop("cachedResultUrl", None)
            return obj
        out = {}
        for k, v in obj.items():
            if k in ("webhookId", "instanceId"):
                continue
            if k == "credentials":                # garde le type et le nom, retire l'ID
                out[k] = {t: {"id": "", "name": c.get("name", "")} for t, c in v.items()}
            elif k == "chatId":
                out[k] = "VOTRE_CHAT_ID"
            else:
                out[k] = nettoyer(v, k)
        return out
    if isinstance(obj, list):
        return [nettoyer(v, cle) for v in obj]
    if isinstance(obj, str):
        return nettoyer_texte(obj)
    return obj
 
 
def main(entree, sortie):
    with open(entree, encoding="utf-8") as f:
        wf = json.load(f)
    wf = nettoyer(wf)
    for k in ("id", "versionId", "pinData", "shared", "triggerCount"):
        wf.pop(k, None)
    wf["active"] = False
    if "settings" in wf:
        wf["settings"].pop("errorWorkflow", None)
    with open(sortie, "w", encoding="utf-8") as f:
        json.dump(wf, f, ensure_ascii=False, indent=2)
    print(f"OK : {sortie}")
 
 
if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage : python nettoyer_export.py entree.json sortie.json")
    main(sys.argv[1], sys.argv[2])
