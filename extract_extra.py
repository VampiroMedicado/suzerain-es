"""Extrae los textos de interfaz/datos que no entraron en corpus.json -> extra_en.json
(lista de textos únicos) y extra_ptr.json (dónde va cada uno)."""
import json, re, os, collections, sys
import UnityPy
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "original_en.bundle")
DOC = set("NewsData CodexEntryData ReportData DecisionData JournalEntryData SituationData DecreeData PolicyData "
          "TokenStatusEffectData BillData SummarySegmentData ConversationData MapTokenData CarouselChoiceOptionData "
          "CarouselChoicePageData MultipleChoicePageData MultipleChoiceOptionData CollectionItemData "
          "HUDPeriodicStatModifierData ArchetypeData OperationData TimelineElementData TutorialPageData "
          "CompassTitleData FactionData".split())
DOC_KEYS = {"Title", "Subtitle", "Description", "HubTitle", "HubDescription", "Text", "CostText", "ErrorMessage",
            "DefaultSegmentText"}
# Campos que se muestran en pantalla (por archivo, o "*" para cualquiera)
KEYS = {
    "*": {"Title", "Subtitle", "Description", "Text", "PanelTitle", "PanelSubtitle", "PanelCounterText",
          "PanelBarText", "StatText", "SummaryTitle", "GroupTitle", "MainTitle", "YAxisTitle", "XAxisTitle",
          "DecreeCounselConfirmationText", "HubWarFragmentTitle", "HubWarFragmentSubtitle", "OperationName",
          "CodexEntryTitle", "CharacterTitle", "LeaderTitle", "StoryPackTitle", "CountryName", "QuoteText",
          "CharacterInfoTitle_1", "CharacterInfoTitle_2", "CharacterInfoTitle_3", "CharacterInfoSubtitle_1",
          "CharacterInfoSubtitle_2", "CharacterInfoSubtitle_3", "demographicTitle", "TopTitle", "LeftTitle",
          "RightTitle", "BottomTitle", "BadText", "GoodText", "NeutralText", "VeryBadText", "VeryGoodText",
          "AffiliationName", "Government", "Language", "Relations", "Result", "Value", "ElementName"},
    "ConnectionPositionData": {"Name"}, "CompositionPageData": {"Name"}, "AdvisorsPageData": {"Name"},
    "FactionsPageData": {"Name"}, "CompositionData": {"GroupName"}, "CollectionItemData": {"GroupName"},
    "MapTokenData": {"Name", "President"}, "CountryDetailsPanelData": {"Government"},
}
NOT_TEXT = re.compile(r"^[A-Za-z0-9_]+$|^[\w.]+\s*(==|!=|=|>|<)|^[\w]+\.[\w.]+$|^#|^Maps/|^\d+(\.\d+)?$")


def visible(file, key, v):
    if file in DOC and key in DOC_KEYS:
        return False  # ya traducido en la tanda principal
    if key not in KEYS["*"] and key not in KEYS.get(file, ()):
        return False
    v = v.strip()
    if not v or not re.search(r"[A-Za-z]", v):
        return False
    if "_" in v and " " not in v:
        return False
    if NOT_TEXT.search(v) and " " not in v and not (v[:1].isupper() and v.isalpha()):
        return False
    return True


def main():
    env = UnityPy.load(SRC)
    uniq, ptrs = collections.OrderedDict(), []
    for o in env.objects:
        if o.type.name != "TextAsset":
            continue
        d = o.read(); name = d.m_Name
        if name.startswith("Flow") or name.startswith("_") or name == "database_version":
            continue
        js = json.loads(d.m_Script)

        def walk(x, ptr, key, iid):
            if isinstance(x, dict):
                for k, v in x.items():
                    walk(v, f"{ptr}.{k}" if ptr else k, k, iid)
            elif isinstance(x, list):
                for j, v in enumerate(x):
                    walk(v, f"{ptr}[{j}]", key, iid)
            elif isinstance(x, str) and visible(name, key, x):
                uniq.setdefault(x, None)
                ptrs.append([name, iid, ptr, x])
        for it in js.get("items", []):
            if isinstance(it, dict):
                walk({k: v for k, v in it.items() if k != "Id"}, "", "", it.get("Id"))
    json.dump(list(uniq), open(os.path.join(HERE, "extra_en.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump(ptrs, open(os.path.join(HERE, "extra_ptr.json"), "w", encoding="utf-8"), ensure_ascii=False)
    c = collections.Counter(p[0] for p in ptrs)
    print(len(uniq), "textos únicos,", len(ptrs), "lugares,", sum(len(s.split()) for s in uniq), "palabras")
    print(c.most_common())


if __name__ == "__main__":
    main()
