"""Runs all tests, or only the named ones: python test.py sperre haltung"""
import copy
import io
import json
import re
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
import zlib
from datetime import datetime, timedelta, timezone
from io import BytesIO
from multiprocessing import Pool
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

import nachbau
from nachbau import ANIMA, APP, CHROMA, CODE, FLUX, KLEIN, KREA, LORAS, OPTIONS, POSE_LORA, QWEN, REBUILT, SDXL, SITE, ZIMAGE, file, maindory, png

ROOT = APP.parents[1]


def kinds(graph):
    return {x["class_type"] for x in graph.values()}


def model_chain(graph):
    """What lies between the sampler and the model, nearest to the sampler first; LoRAs by name."""
    found, at = [], graph["sample"]["inputs"]["model"][0]
    while "model" in graph[at]["inputs"]:
        found.append(graph[at]["inputs"].get("lora_name", graph[at]["class_type"]))
        at = graph[at]["inputs"]["model"][0]
    return found


def tick(k, name, strength=None):
    row = k.page.locator(f'.lora[data-name="{name}"]')
    row.locator("[type=checkbox]").check()
    if strength:
        row.locator("[type=number]").fill(strength)


def take(k, taken=True):
    """Answers the window that shows what a picture brings along."""
    k.page.wait_for_selector("#taker[open]")
    k.page.click("#takeGo" if taken else "#takeNone")
    k.page.wait_for_selector("#taker", state="hidden")


def is_locked(k, content):
    """Chooses a picture to edit and tells whether the page treats it as a possibly real person."""
    k.page.set_input_files("#photo", file("x.png", content))
    k.page.wait_for_selector("#origin:not([hidden])")
    if k.page.evaluate("(async f => !!await fileSettings(f, await storedGraph(f)))(document.querySelector('#photo').files[0])"):
        take(k, False)
    locked = k.page.evaluate("document.querySelector('#loras').disabled")
    assert k.page.is_visible("#lorabox") != locked and not (locked and k.page.is_visible("#modebox"))
    assert k.page.evaluate("name => [...document.querySelector('#model').options].find(o => o.value === name).disabled", REBUILT) == locked
    return locked


def test_bild():
    with maindory() as k:
        tick(k, "stil.safetensors", "0.7")
        g, = k.create("Ein Baum")
        assert g["prompt"]["inputs"]["text"] == "Ein Baum" and g["unet"]["inputs"]["unet_name"] == KREA
        assert g["latent"]["inputs"] == {"width": 1024, "height": 1024, "batch_size": 1}
        assert g["lora0"]["inputs"]["strength_model"] == .7 and model_chain(g) == ["stil.safetensors"]
        # While something is loaded, its name is shown
        said = k.page.evaluate("graph => ['unet', 'clip', 'lora0', 'prompt', 'sample', 'decode'].map(node => phaseOf(node, graph))", g)
        name = k.page.evaluate("document.querySelector('#model').selectedOptions[0].text")
        assert said == [f"Modell wird geladen: {name}", f"Modell wird geladen: {g['clip']['inputs']['clip_name'][:-12]}", "LoRA wird geladen: stil", "Prompt wird ausgewertet",
                        f"Modell wird auf die Grafikkarte geladen: {name}", "Bild wird fertiggestellt"], said
        k.page.evaluate("graph => { progress.x = { node: 'sample', at: Date.now() }; showProgress({ id: 'x', graph }); }", g)
        assert k.text("#detail").endswith(name)
        assert k.page.is_visible("#result")
        k.page.click("#exact > summary")
        k.page.fill("#seed", "18446744073709551615")  # more than a JS number holds
        k.page.select_option("#format", "16:9")
        g, = k.create()
        assert g["sample"]["inputs"]["seed"] == 18446744073709551615, g["sample"]["inputs"]["seed"]
        assert g["latent"]["inputs"]["width"] > g["latent"]["inputs"]["height"]
        k.page.select_option("#size", "0.5")
        k.page.select_option("#format", "9:16")
        g, = k.create()
        assert g["latent"]["inputs"] == {"width": 544, "height": 960, "batch_size": 1}
        k.clear()
        assert k.value("#size") == "1"


def test_zwei_loras():
    """Two figures with their own LoRAs, each on its half of the picture."""
    with maindory() as k:
        page, duo = k.page, lambda g: g["prompt"]["inputs"]
        page.click("#pairFold > summary")
        assert k.value("#pairWay") == "loras" and page.is_hidden("#pairOneStrength") and page.is_hidden("#stage")
        page.click("#pairMore > summary")
        page.select_option("#pairOne", "stil.safetensors")
        page.select_option("#pairTwo", "zweite.safetensors")
        page.fill("#pairTwoStrength", "0.9")
        page.fill("#pairTwoText", "dat1 lacht, blaue Jacke")
        tick(k, "stil.safetensors")
        g, = k.create("stil und dat1 laufen")
        x = duo(g)
        assert g["prompt"]["class_type"] == "Krea2TwoCharacterComposer" and x["base_prompt"] == "the person on the left und the person on the right laufen", x
        assert (x["character_1_lora"], x["character_1_strength"], x["character_1_prompt"]) == ("stil.safetensors", 1, "a person")
        assert (x["character_2_lora"], x["character_2_strength"], x["character_2_trigger"], x["character_2_prompt"]) == ("zweite.safetensors", .9, "dat1", "the person on the right lacht, blaue Jacke"), x
        assert g["sample"]["inputs"]["model"] == ["prompt", 0] and g["sample"]["inputs"]["positive"] == ["prompt", 1] and g["sample"]["inputs"]["negative"] == ["prompt", 4]
        assert not [y for y in g.values() if y["inputs"].get("lora_name") in ("stil.safetensors", "zweite.safetensors")], "neither works on the whole picture"
        assert g["latent"]["inputs"]["width"] > g["latent"]["inputs"]["height"] and not k.uploads
        assert k.stored["/userdata/page-settings.json"]["pairStrength"] == {"zweite.safetensors": .9}
        # The picture counts as made from text, and its settings lead back to the same picture
        page.evaluate("g => { window.kept = settingsOf(g); }", g)
        assert page.evaluate("bytes => madeFromText(new File([new Uint8Array(bytes)], 'x.png'))", list(png(graph=g)))
        page.click("#clear")
        assert k.value("#pairOne") == "" and page.is_hidden("#pairTwoStrength")
        page.evaluate("reuse(kept)")
        page.wait_for_function("document.querySelector('#pairTwo').value === 'zweite.safetensors'")
        assert (k.value("#pairOne"), k.value("#pairOneText"), k.value("#pairTwoStrength"), k.value("#pairTwoText")) == ("stil.safetensors", "", "0.9", "the person on the right lacht, blaue Jacke")
        again, = k.create()
        assert duo(again) == x, duo(again)
        # Remembered for this LoRA, also on the other side
        k.open()
        page.click("#pairFold > summary")
        page.select_option("#pairOne", "zweite.safetensors")
        assert k.value("#pairOneStrength") == "0.9"
        # Another model takes the other way, and back again
        page.select_option("#model", FLUX)
        assert k.value("#pairWay") == "pictures" and "nur mit Krea 2" in page.inner_text("#pairWayInfo") and page.is_hidden("#pairOneStrength") and page.is_hidden("#stage")
        page.select_option("#model", KREA)
        assert k.value("#pairWay") == "loras"
        page.evaluate("document.querySelector('#pairMore').open = true")
        page.select_option("#pairWay", "pictures")
        k.open()
        assert k.value("#pairWay") == "pictures", "remembered"
        page.evaluate("delete localStorage.pairWay")
        k.missing = {*k.missing, "Krea2TwoCharacterComposer"}
        k.open()
        page.click("#pairFold > summary")
        assert k.value("#pairWay") == "pictures" and "Installer" in page.inner_text("#pairWayInfo")


def test_buehne():
    """Two dolls that can be moved, turned and saved decide where the figures go."""
    with maindory() as k:
        page, duo = k.page, lambda g: g["prompt"]["inputs"]
        page.click("#pairFold > summary")
        page.select_option("#pairOne", "stil.safetensors")
        page.select_option("#pairTwo", "zweite.safetensors")
        page.locator("#stage").scroll_into_view_if_needed()
        size = page.evaluate("stageSize()")
        assert abs(size["width"] / size["height"] - 1.5) < .02 and page.is_disabled("#stageReset")

        def drag(x, y, dx, dy):
            box = page.locator("#stage").bounding_box()
            page.mouse.move(box["x"] + x, box["y"] + y)
            page.mouse.down()
            page.mouse.move(box["x"] + x + dx / 2, box["y"] + y + dy / 2)
            page.mouse.move(box["x"] + x + dx, box["y"] + y + dy)
            page.mouse.up()
        turn = lambda dx, dy: drag(*page.evaluate("handleAt(places[chosenDoll], stageSize().width, stageSize().height)"), dx, dy)
        turn(0, 94)  # a quarter each: 60 pixels are one radian
        turn(-94, 0)
        assert page.evaluate("posture(places[0].m)") == "lying on their stomach, head toward the left side of the image"
        drag(size["width"] * .27, size["height"] * .52, size["width"] * .23, size["height"] * .2)
        x, y = page.evaluate("[places[0].x, places[0].y]")
        assert abs(x - .5) < .02 and abs(y - .72) < .02 and page.evaluate("places[1].x") == .73
        # The nearer one is in front, and the extension wants it first
        page.click("#stageWho button:nth-child(2)")
        page.fill("#stageFar", "0.6")
        g, = k.create("stil und dat1 lachen.")
        d = duo(g)
        assert d["direction"] == "Free boxes" and (d["character_1_lora"], d["character_2_lora"]) == ("zweite.safetensors", "stil.safetensors")
        front, back = [[int(v) for v in b.split(",")] for b in d["boxes"].split(";")]
        assert back[2] > 80 and back[3] < 60 and all(b[0] + b[2] <= 100 and b[1] + b[3] <= 100 for b in (front, back)), d["boxes"]
        assert d["base_prompt"].startswith("the person on the left und the person on the right lachen. The person on the right is in the foreground") and "The person on the left is lying" in d["base_prompt"]
        # The picture brings the arrangement back
        page.evaluate("g => { window.kept = settingsOf(g); }", g)
        assert page.evaluate("kept.prompt") == "the person on the left und the person on the right lachen."
        page.click("#clear")
        assert page.evaluate("movedPlaces() === undefined")
        page.evaluate("reuse(kept)")
        page.wait_for_function("document.querySelector('#pairTwo').value === 'zweite.safetensors' && movedPlaces()")
        again, = k.create()
        assert duo(again) == d, duo(again)
        # Saved by name, also for another day, and removed again
        page.evaluate("prompt = () => 'Liegt vorne'")
        page.click("#stageSave")
        k.wait_text("#stageSaid", "Gespeichert")
        assert k.value("#stageSaved") == "Liegt vorne" and len(k.stored["/userdata/arrangements.json"]["Liegt vorne"]) == 2
        k.open()
        page.click("#pairFold > summary")
        page.select_option("#pairOne", "zweite.safetensors")
        page.select_option("#pairTwo", "stil.safetensors")
        page.select_option("#stageSaved", "Liegt vorne")
        assert page.evaluate("places[1].d") == .6
        page.focus("#stage")
        page.keyboard.press("ArrowLeft")
        page.keyboard.press("Shift+ArrowRight")
        assert k.value("#stageSaved") == "" and page.is_hidden("#stageDelete"), "changed since"
        page.select_option("#stageSaved", "Liegt vorne")
        page.click("#stageDelete")
        k.wait_text("#stageSaid", "Gelöscht")
        assert k.stored["/userdata/arrangements.json"] == {}
        # Someone nobody would see
        page.click("#stageReset")
        page.evaluate("places = places.map(x => ({ ...x, x: .5 })), moveDoll(() => ({ d: .4 }))")
        before = len(k.jobs)
        page.fill("#scene", "zwei")
        page.click("#go")
        k.wait_text("#status", "ganz verdeckt")
        assert len(k.jobs) == before


def test_rufname():
    with maindory() as k:
        row = k.page.locator('.lora[data-name="stil.safetensors"]')
        row.locator(".tags .edit").click()
        k.page.fill("#nameNew", "Kim (neu)")
        k.page.fill("#wordNew", " k1m$& neu ")
        k.page.click("#tagClose")
        k.page.wait_for_selector("#tagEditor", state="hidden")
        assert k.stored["/userdata/lora-words.json"] == {"stil.safetensors": "k1m$& neu"}
        text = "kim (neu) und Kim (neu)s, k1m$& neu"
        g, = k.create(text)
        assert g["prompt"]["inputs"]["text"] == text, "not ticked"
        tick(k, "stil.safetensors")
        g, = k.create(text)
        assert g["prompt"]["inputs"]["text"] == "k1m$& neu und Kim (neu)s, k1m$& neu", g["prompt"]["inputs"]["text"]
        assert k.value("#scene") == text
        k.page.click("#catalogOpen")
        k.page.wait_for_selector(".sceneRow")
        assert k.value("#catalogWho") == "k1m$& neu", "the word of the training, not the shown name"
        k.page.click("#catalogClose")
        k.page.click("#modelName")
        assert k.page.is_hidden("#wordForm") and k.page.is_hidden("#triggerForm")


def test_trigger():
    with maindory() as k:
        page, button = k.page, '.lora[data-name="{}"] [title="Trigger Words anzeigen"]'
        stil, zweite = button.format("stil.safetensors"), button.format("zweite.safetensors")
        assert page.is_visible(zweite) and not page.locator(stil).count(), "only the file itself is known"
        known = {"url": "https://civitai.com/models/1", "title": "Stil", "sha256": "00", "words": ["st1l", "<b>rot</b>"]}
        k.source["stil.safetensors"] = ({**known, "words": None}, 200)
        page.click("#findWords")
        k.wait_text("#wordSearchInfo", "neu gestartet")
        k.source["stil.safetensors"] = (known, 200)
        page.click("#findWords")
        k.wait_text("#wordSearchInfo", "Bei 1 von 2 LoRAs")  # the first try already asked for one
        assert k.stored["/userdata/lora-triggers.json"] == {"stil.safetensors": known["words"], "zweite.safetensors": [], "alt.safetensors": []}
        assert page.is_hidden("#wordSearch"), "nothing left to ask"
        page.fill("#scene", "Ein Baum")
        page.click(stil)
        words = page.locator('.lora[data-name="stil.safetensors"] .words button')
        assert words.all_text_contents() == known["words"]
        words.first.click()
        words.first.click()
        assert k.value("#scene") == "st1l, Ein Baum"
        page.click(stil)
        assert page.is_hidden('.lora[data-name="stil.safetensors"] .words')


def test_eigene_trigger():
    """Own trigger words of a LoRA: several, beside its call name, and Civitai does not wipe them."""
    with maindory() as k:
        page, kept = k.page, lambda: k.stored.get("/userdata/lora-triggers.json", {})

        def edit(name):
            page.click(f'.lora[data-name="{name}"] .edit')
            page.wait_for_selector("#tagEditor[open]")

        def close():
            page.click("#tagClose")
            page.wait_for_selector("#tagEditor", state="hidden")
        edit("zweite.safetensors")
        assert "In der Datei steht schon" in k.text("#triggerHelp") and k.value("#triggerNew") == ""
        for name in ("word", "trigger"):
            label, field, button = (page.locator(x).bounding_box() for x in (f"label[for={name}New]", f"#{name}New", f"#{name}Form button.primary"))
            assert label["y"] + label["height"] <= field["y"] and field["x"] < button["x"] and field["width"] > button["width"], "name above, button beside the field"
        close()
        assert kept() == {}, "nothing typed: Civitai can still be asked"
        edit("stil.safetensors")
        page.fill("#wordNew", "mia")
        page.fill("#triggerNew", " film   grain,\n\nred dress, long sleeves\nfilm grain")
        page.click("#triggerForm .primary")
        k.wait_text("#triggerInfo", "Gespeichert")
        assert k.value("#triggerNew") == "film grain\nred dress, long sleeves" and kept() == {"stil.safetensors": ["film grain", "red dress, long sleeves"]}
        # What is found comes on top, also of something not saved yet
        page.fill("#triggerNew", "film grain\nred dress, long sleeves\nneu")
        k.source["stil.safetensors"] = ({"url": "https://civitai.com/models/1", "title": "Stil", "sha256": "00", "words": ["st1l", "film grain"]}, 200)
        page.click("#findSource")
        k.wait_text("#linkInfo", "Gefunden")
        assert k.value("#triggerNew").split("\n") == ["film grain", "red dress, long sleeves", "neu", "st1l"]
        close()
        assert kept()["stil.safetensors"] == ["film grain", "red dress, long sleeves", "neu", "st1l"]
        assert page.locator('.lora[data-name="stil.safetensors"] .words button').all_text_contents() == ["mia", "film grain", "red dress, long sleeves", "neu", "st1l"]
        # Both windows offer the call name and all trigger words
        tick(k, "stil.safetensors")
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        assert page.locator("#maker .triggers button").all_text_contents() == ["+ mia", "+ film grain", "+ red dress, long sleeves", "+ neu", "+ st1l"]
        page.click("#maker .triggers button:has-text('red dress')")
        assert k.text("#makerText").startswith("red dress, long sleeves, Head")
        page.click("#makerClose")
        # Taken away for good
        edit("stil.safetensors")
        page.fill("#triggerNew", "")
        close()
        assert kept() == {"stil.safetensors": []}


def test_uebersicht():
    with maindory() as k:
        page = k.page
        k.create("Ein Baum")
        tick(k, "stil.safetensors")
        k.create("Ein Haus")
        tree, house = k.pictures

        def card(name, inside=""):
            return page.locator(f'#browser .card[data-name="{name}"] {inside}')
        page.click("#browserOpen")
        assert card("stil.safetensors", ".cover").get_attribute("aria-pressed") == "true"
        assert card(REBUILT).count() and not card("alt.safetensors").count(), "the LoRAs of the chosen model, and all models"
        card("stil.safetensors", "img").wait_for()
        assert house in unquote(card("stil.safetensors", "img").get_attribute("src")) and "noch kein Bild" in card("zweite.safetensors").text_content()
        # An old picture that names a LoRA of another model is no example for it
        page.evaluate("house => { details.get(house).loras.push('alt.safetensors'); }", house)
        page.fill("#browserLoraText", "t")
        assert "Bei anderen Modellen gefunden (1)" in k.text("#browserLoras")
        assert not card("alt.safetensors", "img").count() and card("stil.safetensors", "img").count()
        page.evaluate("house => { details.get(house).model = 'sd_xl_base_1.0.safetensors'; showBrowser(); }", house)
        assert card("alt.safetensors", "img").count() and not card("stil.safetensors", "img").count()
        page.fill("#browserLoraText", "")
        # The video model leads to the video window, without a prompt back to its field
        film = card("wan2.2_ti2v_5B_fp16.safetensors")
        assert "Wan 2.2 5B" in film.text_content() and not film.locator(".edit, .mark").count()
        before = k.value("#model")
        film.locator(".cover").click()
        assert page.is_visible("#filmer") and not page.is_visible("#browser") and k.value("#model") == before
        page.keyboard.press("Escape")
        page.click("#browserOpen")
        # A model that is not the chosen one
        card(REBUILT, ".edit").click()
        assert page.input_value("#nameNew") == "" and "umbau_krea" in k.text("#tagLora")
        page.fill("#nameNew", "Mein Umbau")
        page.fill("#tagNew", "Foto")
        page.click("#tagForm button")
        page.wait_for_selector("#tagChoices [aria-pressed=true]")
        page.click("#tagClose")
        page.wait_for_function("document.querySelector('#browserModels').textContent.includes('Mein Umbau')")
        assert k.value("#model") == KREA and k.stored["/userdata/model-names.json"] == {REBUILT: "Mein Umbau"}
        assert page.evaluate("document.activeElement.closest('.card').dataset.name") == REBUILT, "the focus returns to the card"
        card(REBUILT, ".cover").click()
        assert k.value("#model") == REBUILT and "Mein Umbau" in k.text("#browserInfo")
        # The LoRA still fits, but its picture came from another model of the same family
        page.evaluate("house => { details.get(house).model = 'krea2_turbo_nvfp4.safetensors'; showBrowser(); }", house)
        assert not card("stil.safetensors", "img").count() and "Mit diesem Modell noch kein Bild" in card("stil.safetensors").text_content()
        page.evaluate("([house, model]) => { details.get(house).model = model; showBrowser(); }", [house, REBUILT])
        assert card("stil.safetensors", "img").count()
        # A double click shows all pictures of the two, and leaves the choice as it was
        page.evaluate("([tree, model]) => { Object.assign(details.get(tree), { model, loras: ['stil.safetensors'] }); }", [tree, KREA])
        ticked = card("stil.safetensors", ".cover").get_attribute("aria-pressed")
        card("stil.safetensors", ".cover").dblclick()
        made = page.locator("#madeList button")
        assert k.text("#madeTitle") == "stil mit Mein Umbau" and k.text("#madeInfo") == "1 Bild" and made.get_attribute("data-name") == house
        assert card("stil.safetensors", ".cover").get_attribute("aria-pressed") == ticked
        page.evaluate("([tree, model]) => { details.get(tree).model = model; showCovers(); }", [tree, REBUILT])
        assert k.text("#madeInfo") == "2 Bilder" and made.count() == 2
        made.first.click()
        first = page.get_attribute("#zoomed", "src")
        page.keyboard.press("ArrowRight")
        assert page.is_visible("#zoom") and page.get_attribute("#zoomed", "src") != first
        page.keyboard.press("Escape")
        page.click("#madeClose")
        assert page.is_visible("#browser") and page.is_hidden("#made")
        page.evaluate("([tree, model]) => { Object.assign(details.get(tree), { model, loras: [] }); }", [tree, KREA])
        # The LoRA of another model brings its model along
        assert not card("alt.safetensors").count()
        page.fill("#browserLoraText", "alt")
        assert page.locator("#browserLoras .card").count() == 1
        card("alt.safetensors", ".cover").click()
        assert k.value("#model") == SDXL and page.is_checked('.lora[data-name="alt.safetensors"] [type=checkbox]')
        assert not page.is_checked('.lora[data-name="stil.safetensors"] [type=checkbox]')
        assert k.text("#browserPlace").startswith("LoRAs für SDXL") and "Bei anderen" not in k.text("#browserLoras")
        # The left one searches models only, also by what they are made for
        page.fill("#browserModelText", "krea")
        assert page.locator("#browserModels .card").count() == 2 and page.locator("#browserLoras .card").count() == 1
        page.locator("#browserModels .card .name").last.click()
        assert k.value("#model") == REBUILT, "the whole line, not only the picture"
        assert not page.locator("#browserLoras .card").count() or "Bei anderen Modellen" in k.text("#browserLoras")
        page.fill("#browserLoraText", "")
        assert page.eval_on_selector_all("#browserLoras .card", "all => all.map(x => x.dataset.name)")[0] == "stil.safetensors", "the ticked one first"
        page.fill("#browserModelText", "")
        card(SDXL, ".cover").click()
        # Only Civitai knows what an SDXL file is made for
        page.click("#findBases")
        k.wait_text("#browserInfo", "Civitai kennt 0 von 1")
        k.stored["/userdata/file-bases.json"] = {}
        page.evaluate("fileBases.load().then(showBrowser)")
        found = {"url": "https://civitai.com/models/1", "title": "Alt", "sha256": "00", "words": []}
        k.source["alt.safetensors"] = (found, 200)
        page.click("#findBases")
        k.wait_text("#browserInfo", "neu gestartet")
        k.source["alt.safetensors"] = ({**found, "base": "Illustrious"}, 200)
        page.click("#findBases")
        k.wait_text("#browserInfo", "Civitai kennt 1 von 1")
        assert "Für Illustrious gemacht" in page.text_content("#browserLoras h4") and not page.locator("#findBases").count()
        page.click("#browserClose")
        assert not page.is_visible("#browser") and page.evaluate("document.activeElement.id") == "scene"
        # A real photo locks LoRAs and rebuilt models here too
        page.select_option("#model", KREA)
        assert is_locked(k, png())
        page.click("#browserOpen")
        assert card("stil.safetensors", ".cover").is_disabled() and card(REBUILT, ".cover").is_disabled() and card(KREA, ".cover").is_enabled()


def test_datei_loeschen():
    with maindory() as k:
        page = k.page

        def bin_of(name):
            return page.locator(f'#browser .card[data-name="{name}"] .bin')
        page.evaluate("document.querySelector('.lora[data-name=\"zweite.safetensors\"]').dataset.family = 'FLUX 1'")
        page.click("#browserOpen")
        page.click("#browserPlaces button:has-text('Modell fehlt (1)')")
        card = page.locator("#browserLoras .card")
        assert card.count() == 1 and "FLUX 1" in card.text_content() and card.locator(".cover").is_disabled()
        k.file_status = 500
        bin_of("zweite.safetensors").click()
        k.wait_text("#browserInfo", "Nicht gelöscht")
        assert card.count() == 1 and page.locator(".lora[data-name='zweite.safetensors']").count()
        k.file_status = 200
        bin_of("zweite.safetensors").click()
        k.wait_text("#browserInfo", "liegt jetzt im Papierkorb")
        assert k.posts[-1] == ("delete-file", {"name": "zweite.safetensors", "model": False})
        assert not page.locator(".lora[data-name='zweite.safetensors']").count() and page.is_hidden("#browserMore") and k.text("#browserPlace").startswith("LoRAs für")
        # The chosen model: the page goes on with another one
        page.click(f'#browserModels .card[data-name="{KREA}"] .bin')
        k.wait_text("#browserInfo", "liegt jetzt im Papierkorb")
        assert k.posts[-1] == ("delete-file", {"name": KREA, "model": True})
        chosen = k.value("#model")
        assert chosen and chosen != KREA and not page.locator(f'#model option[value="{KREA}"]').count()
        # The video model is no choice in the form
        film = "wan2.2_ti2v_5B_fp16.safetensors"
        bin_of(film).click()
        k.wait_text("#browserInfo", "„Wan 2.2 5B“ liegt jetzt im Papierkorb")
        assert k.posts[-1] == ("delete-file", {"name": film, "model": True}) and k.value("#model") == chosen
        assert not bin_of(film).count() and page.locator("#filmText").evaluate("x => x.hidden"), "no video without its model"
        # With a single model left there is nothing to delete
        page.evaluate("[...document.querySelector('#model').options].slice(1).forEach(o => o.remove()); showBrowser()")
        assert page.locator("#browserModels .card .bin").is_disabled()


def test_zwei_figuren():
    with maindory() as k:
        page = k.page
        page.click("#pairFold > summary")
        page.evaluate("document.querySelector('#pairMore').open = true")
        page.select_option("#pairWay", "pictures")
        page.select_option("#pairOne", "stil.safetensors")
        page.fill("#scene", "stil und dat1 laufen durch den Wald")
        page.click("#go")
        assert not k.jobs, "one figure alone"
        page.select_option("#pairTwo", "zweite.safetensors")
        tick(k, "stil.safetensors")
        one, two, both = k.create(jobs=3)
        assert [model_chain(g) for g in (one, two)] == [["stil.safetensors"], ["zweite.safetensors"]] and "dat1, one adult person" in two["prompt"]["inputs"]["text"]
        assert not [x for x in both.values() if x["inputs"].get("lora_name") in ("stil.safetensors", "zweite.safetensors")], "no LoRA of a figure in the common picture"
        assert "the person from image 1 und the person from image 2 laufen" in both["prompt"]["inputs"]["prompt"] and "photo2" in both
        assert both["latent"]["inputs"]["width"] > both["latent"]["inputs"]["height"] and k.value("#scene").startswith("stil und dat1")
        assert k.uploads["eingabe.png"] and page.locator("#pairShown img").count() == 2
        page.select_option("#model", FLUX)
        both, = k.create()
        assert both["unet"]["inputs"]["unet_name"] == FLUX and "edit2" in both, "the single pictures are kept, any model may join them"
        page.click("#pairAgain")
        page.wait_for_selector("#pairAgain", state="hidden") # saved
        k.create(jobs=3)
        page.select_option("#model", SDXL)
        page.click("#go")
        assert "keine zwei Figuren" in page.evaluate("document.querySelector('#pairOne').validationMessage")
        page.select_option("#model", KREA)
        page.set_input_files("#photo", file("x.png", png()))
        page.wait_for_selector("#origin:not([hidden])")
        g, = k.create("Ein Hut")
        assert page.is_hidden("#pairFold") and "photo2" not in g, "not with a photo"

        def offered():
            return page.evaluate("[...document.querySelector('#pairOne').options].map(o => o.value)")
        k.stored["/userdata/lora-tags.json"] = {"zweite.safetensors": ["Figur"], "stil.safetensors": ["Malerei"]}
        k.clear()
        assert offered() == ["", "alt.safetensors", "stil.safetensors", "zweite.safetensors"], offered()
        page.click("#settingsOpen")
        page.select_option("#figureTag", "Figur")
        k.wait_text("#figureTagInfo", "Gespeichert")
        assert offered() == ["", "zweite.safetensors"]
        assert "FIGUR" in page.inner_text("#figureTag") and page.evaluate("[...document.querySelectorAll('.lora .tags span, #tagFilter button')].map(x => x.innerText).filter(x => x !== x.toUpperCase())") == []
        assert page.evaluate("[...document.querySelectorAll('.lora .tags span')].map(x => x.innerText)") == ["MALEREI", "FIGUR"]
        k.open()
        assert offered() == ["", "zweite.safetensors"], "kept"
        k.stored["/userdata/lora-tags.json"] = {"stil.safetensors": ["Malerei"]}
        k.clear()
        assert len(offered()) == 4, "a tag nobody has any more"


def test_modelle():
    with maindory() as k:
        for model, kind in [(FLUX, "EmptyFlux2LatentImage"), (KLEIN, "EmptyFlux2LatentImage"), (ANIMA, "EmptyLatentImage"), (ZIMAGE, "ModelSamplingAuraFlow"), (CHROMA, "ModelSamplingAuraFlow"), (SDXL, "CheckpointLoaderSimple"),
                            (QWEN, "TextEncodeQwenImage21"), (REBUILT, "EmptySD3LatentImage")]:
            k.page.select_option("#model", model)
            negative = k.page.is_visible("#negative")
            assert negative == (model in (CHROMA, SDXL, QWEN)), model
            if negative:
                k.page.fill("#negative", "unscharf")
            g, = k.create("Ein Baum")
            assert kind in kinds(g) and model in json.dumps(g), (model, kinds(g))
            assert ("unscharf" in json.dumps(g)) == negative, model
            links = [v[0] for x in g.values() for v in x["inputs"].values() if isinstance(v, list)]
            assert all(x in g for x in links), (model, links)
            assert k.page.is_visible("#photobox") == (model in (FLUX, KLEIN, QWEN, REBUILT)), model
            if model == KLEIN:
                assert g["sample"]["inputs"]["steps"] == 4 and g["clip"]["inputs"]["type"] == "flux2", g


def test_mehrere():
    with maindory() as k:
        k.page.click("#scenesFold summary")
        k.page.fill("#scenes", "am Strand\nim Wald")
        assert "2 eingetragen" in k.text("#scenesFold summary")
        k.page.fill("#count", "2")
        assert k.text("#go") == "4 Bilder erstellen"
        made = k.create("Eine Frau, {Szene}, Foto", jobs=4)
        assert [g["prompt"]["inputs"]["text"] for g in made] == ["Eine Frau, am Strand, Foto"] * 2 + ["Eine Frau, im Wald, Foto"] * 2
        seeds = [g["sample"]["inputs"]["seed"] for g in made]
        assert seeds[:2] == seeds[2:] and seeds[1] == seeds[0] + 1, seeds
        k.page.fill("#scenes", "")
        k.page.fill("#count", "1")
        tick(k, "stil.safetensors")
        k.page.select_option("#compare", "stil.safetensors")
        k.page.fill("#strengths", "0,5 1")
        made = k.create(jobs=2)
        assert [g["lora0"]["inputs"]["strength_model"] for g in made] == [.5, 1]


def test_zufall():
    with maindory() as k:
        assert k.page.is_hidden("#random") and k.page.is_hidden("#scenes"), "folded until wanted"
        k.page.click("#randomFold summary")
        k.page.click("#traits button:text-is('Haare')")
        k.wait_text("#randomFold summary", "1 eingetragen")
        assert k.value("#random").startswith("Haare: blond") and k.page.is_disabled("#traits button:text-is('Haare')")
        k.page.fill("#random", "Haare: blond, rot\nHut, Mütze")
        k.page.fill("#count", "4")
        texts = [g["prompt"]["inputs"]["text"] for g in k.create("Eine Frau", jobs=4)]
        assert all(re.fullmatch(r"Eine Frau\W+Haare: (blond|rot), (Hut|Mütze)", x) for x in texts), texts
        assert sum("blond" in x for x in texts) == 2 and sum("Hut" in x for x in texts) == 2, texts


def test_wildcards():
    """Lists from a text file and from a ZIP, which name each other and stay after a reload."""
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("pack/orte.txt", "# Orte\r\nim {tiefen|dunklen} Wald, mit __wetter__\r\n\r\n<lora:x:1> am Strand, mit __wetter__\r\n")
        z.writestr("pack/wetter.txt", "Regen\nNebel", zipfile.ZIP_STORED)
        z.writestr("pack/kreis.txt", "x __kreis__ __kreis__")
        z.writestr("bild.png", b"x")

    def text(name, content):
        return {"name": name, "mimeType": "application/octet-stream", "buffer": content}
    with maindory() as k:
        page = k.page
        page.click("#randomFold summary")
        assert page.is_visible("#wildGo") and page.is_hidden("#wildList") and page.is_hidden("#wildBox")
        page.set_input_files("#wildFiles", [text("Hüte, alt.txt", "Zylinder\nMütze".encode("cp1252")), text("Welt.zip", packed.getvalue()), text("kaputt.zip", b"nichts")])
        k.wait_text("#wildInfo", "4 Listen geladen")
        assert "kaputt.zip“ lässt sich nicht lesen" in k.text("#wildInfo")
        names = page.evaluate("[...document.querySelector('#wildList').options].map(o => o.value)")
        assert sorted(names) == ["", "Hüte alt", "Welt/pack/kreis", "Welt/pack/orte", "Welt/pack/wetter"], names
        k.open()
        page.wait_for_selector("#wildList", state="visible")
        # A reset closes the list and forgets the ticks, the files stay
        page.select_option("#wildList", "Hüte alt")
        page.click("#wildAll")
        page.click("#clear")
        assert k.value("#wildList") == "" and not page.evaluate("document.querySelector('#randomFold').open")
        page.click("#randomFold summary")
        assert page.is_visible("#wildList") and page.is_hidden("#wildBox") and page.is_hidden("#wildDelete")
        page.select_option("#wildList", "Hüte alt")
        assert page.is_visible("#wildBox") and page.is_disabled("#wildUse")
        page.fill("#random", "Hut: __Hüte alt__")
        page.select_option("#wildList", "Welt/pack/orte")
        page.click("#wildAdd")
        assert k.value("#random") == "Hut: __Hüte alt__\n__Welt/pack/orte__"
        page.fill("#count", "4")
        texts = [g["prompt"]["inputs"]["text"] for g in k.create("Eine Frau", jobs=4)]
        assert all(re.fullmatch(r"Eine Frau, Hut: (Zylinder|Mütze), (im (tiefen|dunklen) Wald|am Strand), mit (Regen|Nebel)", x) for x in texts), texts
        assert sum("Mütze" in x for x in texts) == 2 and sum("Strand" in x for x in texts) == 2, texts
        page.fill("#count", "1")
        page.fill("#random", "__kreis__")
        assert "__" not in k.create("Eine Frau")[0]["prompt"]["inputs"]["text"]
        page.fill("#random", "__fehlt__")
        page.click("#randomFold summary")
        page.click("#go")
        k.wait_text("#status", "„fehlt“ gibt es hier nicht")
        assert page.is_visible("#random"), "opened to show the line"
        page.fill("#random", "Hut: __Hüte alt__\n__Welt/pack/orte__")
        for old, name, new in (("Hüte alt", " Kopf: / Bedeckung ", "Kopf - Bedeckung"), ("Welt/pack/orte", "Reise", "Reise/pack/orte")):
            page.select_option("#wildList", old)
            page.evaluate("name => { prompt = () => name; }", name)
            page.click("#wildRename")
            k.wait_text("#wildInfo", "Heißt jetzt")
            assert k.value("#wildList") == new, k.value("#wildList")
        assert k.value("#random") == "Hut: __Kopf - Bedeckung__\n__Reise/pack/orte__"
        page.evaluate("prompt = () => 'kopf - bedeckung'")
        page.click("#wildRename")
        k.wait_text("#wildInfo", "gibt es schon")
        k.open()
        page.wait_for_selector("#wildList option", state="attached")
        page.evaluate("document.querySelector('#randomFold').open = true")
        page.select_option("#wildList", "Reise/pack/orte")
        page.click("#wildDelete")
        k.wait_text("#wildInfo", "Gelöscht")
        assert k.stored["/userdata/wildcards.json"] == {"Kopf - Bedeckung": {"Kopf - Bedeckung": ["Zylinder", "Mütze"]}}


def test_wildcard_szenen():
    """Lines of a list become scenes; what they say about LoRAs counts for their picture only."""
    lines = ["(rusty:1.2) robot in a ((big:1.1) hall:1.3), 16:9 <lora:zweite:0.6> <model:Anderes XL>", "{red|red} car <lora:alt:1>, night", "blue boat <lora:gibtsnicht>", "<lora:stil:0.5>", "<model:nur das>", "__a__ hill"]
    with maindory() as k:
        page = k.page
        page.click("#randomFold summary")
        page.set_input_files("#wildFiles", {"name": "Welt.txt", "mimeType": "text/plain", "buffer": "\n".join(lines).encode()})
        k.wait_text("#wildInfo", "1 Liste geladen")
        shown = page.eval_on_selector_all("#wildLines label", "all => all.map(x => x.innerText.replace(/\\s*\\n\\s*/g, ' | '))")
        assert shown == ["rusty robot in a big hall, 16:9 | LoRA „zweite“ 0,6 · Modell laut Liste: Anderes XL", "{red|red} car, night | LoRA „alt“ passt nicht", "blue boat | LoRA „gibtsnicht“ fehlt",
                         "Kein Text, nur eine LoRA | LoRA „stil“ 0,5", "__a__ hill"], shown
        assert page.is_disabled("#wildUse")
        page.fill("#random", "__Welt__")
        page.click("#wildAll")
        page.locator("#wildLines input").last.uncheck()
        assert k.text("#wildUse") == "4 als Szenen eintragen"
        page.click("#wildUse")
        assert k.value("#random") == "" and "wer oder was" in k.text("#wildInfo")
        assert k.value("#scenes").split("\n") == ["rusty robot in a big hall, 16:9 <lora:zweite:0.6>", "red car <lora:alt:1>, night", "blue boat <lora:gibtsnicht>", "<lora:stil:0.5>"], k.value("#scenes")
        tick(k, "stil.safetensors", "0.9")
        made = k.create("Mia", jobs=4)
        assert [g["prompt"]["inputs"]["text"] for g in made] == ["Mia, rusty robot in a big hall, 16:9", "Mia, red car, night", "Mia, blue boat", "Mia"]
        assert [sorted(model_chain(g)) for g in made] == [["stil.safetensors", "zweite.safetensors"], ["stil.safetensors"], ["stil.safetensors"], ["stil.safetensors"]], "each for its own picture"
        strengths = {x["inputs"]["lora_name"]: x["inputs"]["strength_model"] for x in made[0].values() if "lora_name" in x["inputs"]}
        assert strengths == {"stil.safetensors": .9, "zweite.safetensors": .6} and made[3]["lora0"]["inputs"]["strength_model"] == .9, "a ticked one keeps its strength"
        # Never for what could be a photo
        assert is_locked(k, png())
        page.fill("#scenes", "at night <lora:zweite:0.6>")
        g, = k.create("Mia")
        assert not {"stil.safetensors", "zweite.safetensors"} & {x["inputs"].get("lora_name") for x in g.values()} and "<lora" not in json.dumps(g)
        assert not k.errors, k.errors


def test_vorschau():
    with maindory() as k:
        g, = k.create("Ein Baum", "#tryout")
        assert g["save"]["class_type"] == "PreviewImage" and g["latent"]["inputs"]["width"] == 512 and not k.pictures


def test_sperre():
    """LoRAs, Rebalance and rebuilt models never reach a photo that might show a real person."""
    with maindory() as k:
        own, = k.create("Ein Baum")
        tick(k, "stil.safetensors")
        k.page.select_option("#mode", "rebalance")
        assert "ConditioningKrea2Rebalance" in kinds(k.create()[0])
        k.page.select_option("#model", REBUILT)
        assert is_locked(k, png()), "without a graph"
        assert k.value("#model") == KREA
        g, = k.create("Mach den Himmel blau")
        assert "ConditioningKrea2Rebalance" not in kinds(g) and model_chain(g) == ["Krea2EditModelPatch", "krea2_identity_edit_v2_r128.safetensors"], model_chain(g)
        assert "_meta" not in g["photo"]
        assert is_locked(k, png(graph=g)), "a changed photo"
        assert not is_locked(k, png(graph=own)), "a picture made from text"
        g, = k.create()
        assert "stil.safetensors" in model_chain(g) and g["photo"]["_meta"], model_chain(g)
        assert not is_locked(k, png(graph=g)), "changed, but still nobody real"

        photo = {"class_type": "LoadImage", "inputs": {"image": "foto.png"}}
        assert is_locked(k, png(graph={**own, "photo": photo})), "a text graph with a photo in it"
        assert is_locked(k, png(graph={**own, "x": {"class_type": "Fremd", "inputs": {}}})), "an unknown node"
        assert is_locked(k, png(graph={"photo": photo, "save": own["save"]})), "without a sampler"
        # Even past the locks of the form the job itself is refused
        assert k.page.evaluate("""model => { try { graph("x", { width: 64, height: 64, name: "a" }, false, "normal", 1, {}, [], model, { seed: "1" }); return false; }
                                  catch (e) { return e.message.includes("gesperrt"); } }""", REBUILT)


def test_haltung():
    with maindory() as k:
        k.page.set_input_files("#pose", file("p.png", png(60, 90)))
        tick(k, "stil.safetensors")
        g, = k.create("Ein Ritter")
        assert g["bones"]["inputs"]["draw_face"] is False and model_chain(g) == [POSE_LORA, "stil.safetensors"], model_chain(g)
        readers = {x["class_type"] for x in g.values() if ["posePhoto", 0] in x["inputs"].values()}
        assert readers == {"RTDETR_detect", "SDPoseKeypointExtractor"}, readers
        assert g["latent"]["inputs"]["width"] < g["latent"]["inputs"]["height"]

        assert not is_locked(k, png(graph=g))
        assert k.page.is_disabled("#pose") and "SDPoseDrawKeypoints" not in kinds(k.create()[0])
        face, direct = copy.deepcopy(g), copy.deepcopy(g)
        face["bones"]["inputs"]["draw_face"] = True
        assert is_locked(k, png(graph=face)), "with a face it is a likeness"
        direct["source"]["inputs"]["pixels"] = ["posePhoto", 0]
        assert is_locked(k, png(graph=direct)), "the photo itself reaches the model"
        k.page.set_input_files("#photo", [])
        k.page.select_option("#model", FLUX)
        assert k.page.is_disabled("#pose")
        k.gallery(next(iter(k.pictures)))
        k.page.click("#toPose")
        k.page.wait_for_function("model => document.querySelector('#model').value === model", arg=KREA)
        assert k.page.is_enabled("#pose") and k.page.is_visible("#poseShown")


def test_zweites_bild():
    """Two figures meet in one picture, but only if both are proven to be invented."""
    with maindory() as k:
        own, = k.create("Eine Frau")
        k.create("Ein Mann")
        woman, man = k.pictures
        assert k.page.is_hidden("#secondBox")
        assert is_locked(k, png()) and k.page.is_disabled("#second"), "with a photo first"
        k.gallery(woman)
        assert k.page.is_hidden("#toSecond")
        k.page.click("#editWhole")
        take(k, False)
        k.page.wait_for_selector("#second:enabled")
        k.page.set_input_files("#second", file("foto.png", png()))
        k.wait_text("#secondInfo", "echte Person")
        assert k.page.evaluate("document.querySelector('#second').files.length") == 0
        k.gallery(man)
        k.page.click("#toSecond")
        k.page.wait_for_selector("#secondShown", state="visible")
        one, two = k.page.evaluate("['#preview', '#secondShown'].map(x => document.querySelector(x).getBoundingClientRect().toJSON())")  # at once, the page still scrolls
        assert one["y"] == two["y"] and one["x"] + one["width"] <= two["x"] and abs(two["width"] - two["height"]) < 1, (one, two)
        k.page.select_option("#format", "3:2")
        for model in (KREA, FLUX, KLEIN, QWEN):
            k.page.select_option("#model", model)
            g, = k.create("Beide gehen spazieren")
            readers = {x: {y["class_type"] for y in g.values() if [x, 0] in y["inputs"].values()} for x in ("photo", "photo2")}
            assert readers["photo"] == readers["photo2"] and readers["photo"], (model, readers)
            assert g["photo"]["inputs"]["image"] != g["photo2"]["inputs"]["image"]
            assert "image 2 together" in g["prompt"]["inputs"].get("text", g["prompt"]["inputs"].get("prompt"))
            links = [v[0] for x in g.values() for v in x["inputs"].values() if isinstance(v, list)]
            assert all(x in g for x in links) and set(g) - {"save"} <= set(links) | {"latent"}, (model, set(g) - set(links))
        k.gallery(list(k.pictures)[-1])
        assert "aus zwei Bildern" in k.text("#facts") and "image 1" not in k.text("#facts")
        k.page.click("#close")
        # Even past the locks of the form the job itself is refused
        assert k.page.evaluate("""async model => {
            const own = document.querySelector("#photo").files[0], photo = new File([await (await fetch("/api/view?type=temp&filename=a")).blob()], "foto.png");
            try { await create(own, "x", false, "normal", 1, {}, [], model, { seed: "1", second: photo }, {}); return false; } catch (e) { return e.message.includes("wenn beide hier"); }
        }""", KREA)
        # One checked and one unchecked picture prove nothing
        half = copy.deepcopy(g)
        del half["photo2"]["_meta"]
        assert not is_locked(k, png(graph=g))
        assert is_locked(k, png(graph=half))
        assert k.page.is_hidden("#secondShown"), "it does not count with a photo first"


def test_zwei_anhaken():
    with maindory() as k:
        k.page.select_option("#model", SDXL)  # cannot use pictures, so the page has to change it
        k.create("Eine Frau")
        k.create("Ein Mann")
        woman, man = k.pictures
        k.pictures["foto.png"] = png()

        def choose(*names):
            k.gallery()
            for name in names:
                k.page.hover(f'#thumbs > div[data-name="{name}"]')
                k.page.check(f'#thumbs > div[data-name="{name}"] [type=checkbox]')

        def files():
            return k.page.evaluate("['#photo', '#second'].map(x => document.querySelector(x).files[0]?.name)")
        choose(woman)
        assert k.page.is_hidden("#pairSelected"), "one is not enough"
        choose(woman, "foto.png")
        k.page.click("#pairSelected")
        k.wait_text("#deleteInfo", "nicht mit Fotos")
        assert files() == [None, None]
        for first, second in ((woman, man), (man, woman)):  # as ticked, not as shown
            choose(first, second)
            k.page.click("#pairSelected")
            k.page.wait_for_selector("#selection", state="hidden")
            assert files() == [first, second], files()
        assert k.value("#model") == KREA
        # One dragged onto the other: they change places, with their previews, and a chosen format stays
        k.page.wait_for_selector("#previews.swaps")
        k.page.select_option("#format", index=2)
        shape = k.value("#format")
        size = "['#preview', '#secondShown'].map(x => document.querySelector(x).src)"
        before = k.page.evaluate(size)
        for a, b, wanted in (("#preview", "#secondShown", [woman, man]), ("#secondShown", "#preview", [man, woman])):
            k.page.drag_and_drop(a, b)
            k.page.wait_for_selector("#previews.swaps")
            assert files() == wanted and k.value("#format") == shape, (files(), k.value("#format"))
            k.page.wait_for_function("['#preview', '#secondShown'].every(x => document.querySelector(x).naturalWidth)")
        assert not set(before) & set(k.page.evaluate(size)) and not k.page.locator(".aim").count()
        k.page.drag_and_drop("#preview", "#preview")
        assert files() == [man, woman], "dropped on itself"
        # Training pictures: each one has its own part
        k.page.evaluate("document.querySelector('#scene').value = SAME_PERSON")
        k.page.drag_and_drop("#preview", "#secondShown")
        assert files() == [man, woman]
        k.page.select_option("#format", "")
        g, = k.create("Beide gehen spazieren")
        assert "photo2" in g

        def remove(field):
            k.page.click(f'.picked button[data-field="{field}"]')
        tick(k, "stil.safetensors")
        remove("photo")
        k.page.wait_for_selector("#second:enabled")
        assert files() == [woman, None] and k.page.is_visible("#preview") and k.page.is_hidden("#secondShown"), "the second one moves up"
        choose(man, woman)
        k.page.click("#pairSelected")
        k.page.wait_for_selector("#selection", state="hidden")
        remove("second")
        assert files() == [man, None]
        k.page.set_input_files("#pose", file("p.png", png()))
        remove("photo")
        assert files() == [None, None] and k.page.is_hidden("#preview") and k.page.is_hidden("#secondBox")
        assert k.page.is_visible("#poseShown") and k.value("#scene") == "Beide gehen spazieren", "everything else stays"
        assert k.page.is_checked('.lora[data-name="stil.safetensors"] [type=checkbox]')
        remove("pose")
        assert k.page.is_hidden("#poseShown") and "LoadImage" not in kinds(k.create()[0])


def test_uebernehmen():
    """The settings of a picture lead to exactly the same job again."""
    with maindory() as k:
        for model, lora in ((KREA, "stil.safetensors"), (SDXL, "alt.safetensors")):
            k.clear()
            k.page.select_option("#model", model)
            if model == KREA:
                k.page.select_option("#mode", "rebalance")
            tick(k, lora, "0.6")
            k.page.select_option("#format", "3:4")
            first, = k.create("Ein Haus")
            k.clear()
            assert k.value("#scene") == "" and not k.page.locator(".lora :checked").count()
            k.gallery(list(k.pictures)[-1])
            k.page.click("#reuse")
            take(k)
            k.page.wait_for_function("document.querySelector('#scene').value && document.querySelector('#seed').value")
            again, = k.create()
            for g in (first, again):
                del g["save"]["inputs"]["filename_prefix"]
            assert first == again, (first, again)


def test_unpassende_lora():
    with maindory() as k:
        tick(k, "stil.safetensors")
        clean, = k.create("Ein Haus")
        name, = k.pictures
        k.gallery(name)
        button = k.page.locator("#facts button")
        assert not button.count() and "ohne Wirkung" not in k.text("#facts")
        g = copy.deepcopy(clean)
        g["lora1"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": g["sample"]["inputs"]["model"], "lora_name": "alt.safetensors", "strength_model": 1}}
        g["sample"]["inputs"]["model"] = ["lora1", 0]
        k.pictures[name], k.found = png(graph=g), png(graph=clean)
        k.page.click("#close")
        k.gallery(name)
        assert button.text_content() == "Unpassende LoRA entfernen" and k.text("#facts").count("ohne Wirkung") == 1
        k.file_status = 405
        button.click()
        k.wait_text("#viewerInfo", "neu gestartet")
        k.file_status = 200
        button.click()
        k.page.wait_for_function("!document.querySelector('#facts').textContent.includes('ohne Wirkung')")
        assert k.posts[-1] == ("drop-loras", {"name": name, "loras": ["alt.safetensors"]})
        k.page.wait_for_function("document.querySelector('#facts').textContent.includes('stil')")
        assert not button.count() and k.page.is_hidden("#viewerInfo")


def test_datum():
    """When a picture was made: from its name, otherwise the date of the file, and nothing if there is none."""
    with maindory() as k:
        page = k.page
        k.pictures["bild_2026-12-28_08-08-30_00001_.png"] = png()
        k.pictures["strand.png"] = png()
        k.gallery("bild_2026-12-28_08-08-30_00001_.png")
        page.wait_for_function("document.querySelector('#facts').textContent.includes('Erstellt28.12.2026, 08:08 Uhr')")
        page.click("#close")
        k.gallery("strand.png")
        there = datetime(2026, 12, 27, 11, 5, tzinfo=timezone.utc).astimezone()
        page.wait_for_function(f"document.querySelector('#facts').textContent.includes('Dateidatum{there:%d.%m.%Y, %H:%M} Uhr')")
        assert "Erstellt" not in k.text("#facts")
        assert page.evaluate("timeRow('strand.png', new Response(''))") == [] == page.evaluate("timeRow('x_2026-99-99_99-99-99.png', new Response(''))")


def test_kommentar():
    """An own note in the picture: saved on leaving the field, found by the search, and Del only deletes letters there."""
    with maindory() as k:
        page = k.page
        k.create("Ein Baum")
        k.create("Ein Haus")
        tree, house = k.pictures
        k.pictures["foto.jpg"] = b"\xff\xd8\xff" + bytes(20)
        k.gallery(tree)
        page.wait_for_selector("#comment")
        page.fill("#comment", "Schönste Äste 🌳")
        page.press("#comment", "Home")
        page.keyboard.press("Delete")
        page.keyboard.press("ArrowRight")
        assert k.value("#comment") == "chönste Äste 🌳" and page.is_visible("#viewer") and not k.stored.get("/userdata/picture-trash.json")
        k.file_status = 405
        page.focus("#close")
        k.wait_text("#commentInfo", "neu gestartet")
        k.file_status = 200
        page.focus("#comment")
        page.keyboard.press("Escape")
        page.wait_for_function("!document.querySelector('#viewer').open")
        page.wait_for_timeout(200)
        assert k.posts[-1] == ("comment", {"name": tree, "text": "chönste Äste 🌳"})
        page.fill("#byText", "schönste")
        assert k.shown() == []
        page.fill("#byText", "chönste ä")
        assert k.shown() == [tree]
        page.fill("#byText", "")
        k.gallery(tree)
        page.wait_for_function("document.querySelector('#comment').value === 'chönste Äste 🌳'")
        count = len(k.posts)
        page.click("#newer")
        page.wait_for_function("document.querySelector('#comment').value === ''")
        page.click("#close")
        page.wait_for_timeout(100)
        assert len(k.posts) == count, "nothing was changed"
        assert not is_locked(k, k.pictures[tree]), "still known as made from text"


def test_bilder():
    with maindory() as k:
        k.create("Ein Baum")
        k.page.select_option("#model", FLUX)
        k.create("Ein Haus am Meer")
        tree, house = k.pictures
        k.gallery()
        assert k.shown() == [house, tree]
        k.page.fill("#byText", "meer")
        k.wait_text("#galleryInfo", "1 von 2")
        assert k.shown() == [house]
        k.page.fill("#byText", "")

        def click(name, what):
            k.page.hover(f'#thumbs > div[data-name="{name}"]')
            k.page.click(f'#thumbs > div[data-name="{name}"] {what}')
        click(tree, ".star")
        k.page.check("#byStar")
        k.wait_text("#galleryInfo", "1 von 2")
        assert k.shown() == [tree] and k.stored["/userdata/favorites.json"] == {tree: True}
        k.page.uncheck("#byStar")
        click(tree, ".bin")
        k.page.wait_for_function("document.querySelectorAll('#thumbs > div:not([hidden])').length === 1")
        assert k.shown() == [house] and not k.deleted, "the own bin deletes no file"
        k.page.click("#folders button:has-text('Papierkorb')")
        assert k.shown() == [tree]
        click(tree, ".bin")
        k.page.wait_for_function("document.querySelectorAll('#thumbs > div').length === 1")
        assert k.deleted == [tree]


def test_archiv():
    """Pictures move into the archive and back, one by one, ticked or in the large view. Its folder is only read when it is opened."""
    with maindory() as k:
        page, posts = k.page, lambda: [x[1] for x in k.posts if x[0] == "archive"]
        a, b, c, d = names = [f"bild_2026-12-20_1{i}-00-00_00001_.png" for i in (1, 2, 3, 4)]
        for name in names:
            k.pictures[name] = png()
        k.gallery()
        assert page.locator("#folders button").count() == 0
        page.check(f'[data-name="{a}"] input')
        assert page.is_hidden("#archiveSelected"), "without a folder there is no archive"
        old = "bild_2026-12-20_12-30-00_00001_.png"
        k.archive = {old: png()}
        k.stored["/userdata/picture-folders.json"] = {"Mia": [b]}
        k.stored["/userdata/favorites.json"] = {b: True}
        k.stored["/userdata/picture-trash.json"] = {a: True}
        page.reload()
        k.ready()
        k.gallery()
        page.wait_for_function("details.size === 4")
        assert k.shown() == [d, c, b] and not posts() and old not in page.content()

        # Several at once; the archive is still unread
        for name in (b, d):
            page.check(f'[data-name="{name}"] input')
        page.keyboard.press("i")
        page.wait_for_function("document.querySelectorAll('#thumbs > div:not([hidden])').length === 1")
        assert k.shown() == [c] and sorted(k.archive) == sorted([old, b, d]) and page.is_hidden("#selection")
        assert page.locator('#folders [data-tag="archive"]').inner_text() == "Archiv" and "names" not in posts()
        page.click('#folders [data-tag="archive"]')
        k.wait_text("#galleryInfo", "3 Bilder im Archivordner")
        assert k.shown() == [d, old, b] and page.locator('#folders [data-tag="archive"]').inner_text() == "Archiv (3)"
        assert page.is_hidden("#archiveSelected") and page.is_hidden("#trashEmpty")
        page.wait_for_function("details.size === 5")

        # Large: what needs the file in its folder is not offered; back again, the next one follows
        page.click(f'[data-name="{old}"] .open')
        page.wait_for_selector("#reuseBox:not([hidden])")
        assert page.is_visible("#storedHint") and page.is_hidden("#cutOut") and page.is_hidden("#archiveShown") and k.text("#trashShown") == "Zurückholen"
        page.click("#trashShown")
        page.wait_for_function("name => pictures[current] === name", arg=b)
        assert sorted(k.archive) == sorted([b, d])
        page.click("#trashShown")
        page.wait_for_function("name => pictures[current] === name", arg=d)
        page.click("#close")
        page.click('#folders [data-tag="all"]')
        assert k.shown() == [c, old, b], "each at the place of its time"
        assert page.evaluate("name => [folderOf(name), isStar(name)]", b) == ["f:Mia", True]

        # From the large view into the archive, taken back with a key
        page.click(f'[data-name="{old}"] .open')
        page.wait_for_selector("#reuseBox:not([hidden])")
        assert page.is_hidden("#storedHint") and page.is_visible("#cutOut")
        page.keyboard.press("i")
        page.wait_for_function("name => pictures[current] === name", arg=b)
        page.keyboard.press("Escape")
        page.keyboard.press("Control+z")
        k.wait_text("#importInfo", "1 Bild zurückgeholt")
        assert k.shown() == [c, old, b] and list(k.archive) == [d]

        # What is in the bin can be kept after all; emptying the bin spares the archive
        page.click('#folders [data-tag="trash"]')
        page.check(f'[data-name="{a}"] input')
        page.click("#archiveSelected")
        page.wait_for_function("!Object.keys(trash.all).length")
        assert sorted(k.archive) == sorted([a, d]) and not k.deleted

        # Really deleted only from its own view
        page.click('#folders [data-tag="archive"]')
        page.hover(f'[data-name="{a}"]')
        page.click(f'[data-name="{a}"] .bin')
        k.wait_text("#galleryInfo", "1 Bild im Archivordner")
        assert k.deleted == [a] and list(k.archive) == [d]

        # A missing drive: said, nothing lost, and the picture stays where it is
        k.archive_error = "Der Archivordner ist nicht erreichbar."
        page.click('#folders [data-tag="all"]')
        page.check(f'[data-name="{c}"] input')
        page.check(f'[data-name="{b}"] input')
        page.click("#archiveSelected")
        k.wait_text("#deleteInfo", "2 von 2 Bildern nicht verschoben. Der Archivordner ist nicht erreichbar.")
        assert k.shown() == [c, old, b] and page.locator("#thumbs :checked").count() == 2
        page.click("#unselect")
        page.reload()
        k.ready()
        k.gallery()
        page.click('#folders [data-tag="archive"]')
        k.wait_text("#galleryInfo", "nicht erreichbar")
        k.archive_error = ""
        page.click('#folders [data-tag="archive"]')
        k.wait_text("#galleryInfo", "1 Bild im Archivordner")
        k.errors.clear()  # the browser itself reports the 500


def test_archiv_explorer():
    """The archive as a place in both panes: by dragging, with the button and in the large view, each step can be taken back."""
    with maindory() as k:
        page = k.page
        a, b, c = names = [f"bild_2026-12-20_1{i}-00-00_00001_.png" for i in (3, 2, 1)]
        for name in reversed(names):
            k.pictures[name] = png()
        old = "bild_2026-12-19_10-00-00_00001_.png"
        k.archive = {old: png()}
        k.stored["/userdata/picture-folders.json"] = {"Mia": [a], "Geheim": [old]}
        k.stored["/userdata/private-folders.json"] = {"folders": ["Geheim"]}
        page.reload()
        k.ready()
        k.gallery()
        page.click("#explorerOpen")
        left, right = page.locator(".pane").nth(0), page.locator(".pane").nth(1)

        def row(pane, place):
            return pane.locator(f'[data-place="{place}"]')

        def tile(pane, name):
            return pane.locator(f'[data-name="{name}"]')

        def shown(pane, *wanted):
            page.wait_for_function("([i, names]) => JSON.stringify([...document.querySelectorAll('.pane')[i].querySelectorAll('.paneList > div')].map(x => x.dataset.name)) === JSON.stringify(names)", arg=[0 if pane is left else 1, list(wanted)])
        assert row(left, "archive").locator(".number").inner_text() == ""
        tile(left, a).drag_to(row(left, "archive"))
        k.wait_text("#explorerInfo", "1 Bild verschoben: Archiv.")
        shown(left, b, c)
        row(right, "archive").click()
        shown(right, a, old)
        assert row(left, "archive").locator(".number").inner_text() == "2" and right.locator(".put").is_hidden() and right.locator(".bin").inner_text() == "Zurückholen"
        # Out of it into a folder, and that taken back: again in the archive, with its old folder
        row(left, "none").click()
        tile(right, a).drag_to(left.locator(".paneList"))
        shown(right, old)
        page.wait_for_function("name => !placed.has(name)", arg=a)
        page.click("#explorerUndo")
        k.wait_text("#explorerInfo", "Rückgängig gemacht")
        shown(right, a, old)
        assert page.evaluate("name => placed.get(name)", a) == "Mia" and sorted(k.archive) == sorted([a, old])
        # Never from the archive into the bin of the page
        tile(right, a).drag_to(row(right, "trash"))
        page.wait_for_timeout(100)
        shown(right, a, old)
        # Large view
        row(left, "all").click()
        tile(left, b).dblclick()
        page.wait_for_selector("#zoom[open]")
        page.keyboard.press("i")
        k.wait_text("#zoomInfo", "Ins Archiv gelegt")
        assert b in k.archive and b not in k.pictures
        page.keyboard.press("Control+z")
        k.wait_text("#zoomInfo", "Zurückgeholt")
        assert b in k.pictures
        page.keyboard.press("Escape")
        # Private pictures stay hidden there too, and come back with Alt+P
        page.keyboard.press("Alt+p")
        shown(right, a)
        page.keyboard.press("Alt+p")
        shown(right, a, old)
        # Hidden while the archive is still being read: it comes all the same, without them
        held = []
        page.reload()
        k.ready()
        k.gallery()
        page.route("**/archive?names", held.append)
        page.click("#explorerOpen")
        row(right, "archive").click()
        page.wait_for_timeout(200)
        page.keyboard.press("Alt+p")
        page.wait_for_function("privacy.all.hidden")
        page.wait_for_timeout(200)
        assert held
        page.unroute("**/archive?names")
        for x in held:
            k.answer(x)
        shown(right, a)
        # Alt+P again while the first one is still being saved shows them again, and they count as hidden until then
        page.keyboard.press("Alt+p")
        shown(right, a, old)
        held.clear()
        page.route("**/private-folders.json?overwrite=true", held.append)
        page.keyboard.press("Alt+p")
        shown(right, a)
        page.wait_for_timeout(300)
        assert held and page.evaluate("privacy.all.hidden")
        page.keyboard.press("Alt+p")
        page.wait_for_timeout(200)
        page.unroute("**/private-folders.json?overwrite=true")
        for x in held:
            k.answer(x)
        shown(right, a, old)


def test_unterordner():
    with maindory() as k:
        page, stored = k.page, lambda: k.stored["/userdata/picture-folders.json"]
        for text in ("Ein Baum", "Ein Haus", "Ein See"):
            k.create(text)
        tree, house, lake = k.pictures
        k.stored["/userdata/picture-folders.json"] = {"Mia": [tree, house], "Mia 2": [], "Strand": [lake]}
        k.gallery()

        def tag(key):
            return f"#folders button[data-tag='{key}']"

        def texts():
            return [x.inner_text() for x in page.query_selector_all("#folders button")]
        page.click(tag("f:Strand"))
        page.dblclick(tag("f:Strand"))
        page.wait_for_selector(tag("f:Strand") + ".start")
        page.select_option("#folderInto", "f:Mia")
        page.wait_for_selector(tag("f:Mia/Strand") + ".start")
        assert stored() == {"Mia": [tree, house], "Mia 2": [], "Mia/Strand": [lake]}, stored()
        assert k.shown() == [lake] and page.get_attribute(tag("f:Mia"), "aria-pressed") == "true"
        page.click(tag("f:Mia"))
        assert k.shown() == [lake, house, tree], "with everything below it"
        assert texts() == ["Alle (3)", "Ohne Ordner (0)", "Mia (3)", "Mia 2 (0)", "Ohne Unterordner (2)", "Strand (1)"], texts()
        # A new one straight from the selection, a slash is no way to a deeper one
        page.click(tag("n:Mia"))
        assert k.shown() == [house, tree]
        page.check(f'#thumbs > div[data-name="{tree}"] input')
        page.evaluate("prompt = () => ' Wald / Wiese '")
        page.select_option("#moveSelected", "sub")
        page.wait_for_selector(tag("f:Mia/Wald - Wiese"))
        assert stored()["Mia/Wald - Wiese"] == [tree] and k.shown() == [house]
        # Renaming the upper one takes the others along, also the one it starts with
        page.click(tag("f:Mia"))
        page.evaluate("prompt = () => 'mia 2'")
        page.click("#folderRename")
        k.wait_text("#deleteInfo", "gibt es schon")
        page.evaluate("prompt = () => 'Kim'")
        page.click("#folderRename")
        page.wait_for_selector(tag("f:Kim/Strand") + ".start")
        assert sorted(stored()) == ["Kim", "Kim/Strand", "Kim/Wald - Wiese", "Mia 2"], stored()
        # Deeper still, then away with the middle one
        page.click(tag("f:Kim/Strand"))
        page.evaluate("prompt = () => 'Abend'")
        page.click("#folderSub")
        page.wait_for_selector(tag("f:Kim/Strand/Abend") + "[aria-pressed=true]")
        page.click(tag("f:Kim/Strand"))
        page.click("#folderDelete")
        page.wait_for_function("!document.querySelector('#folders').textContent.includes('Strand')")
        assert stored() == {"Kim": [house, lake], "Mia 2": [], "Kim/Wald - Wiese": [tree]}, stored()
        page.click("#folderDelete")
        page.wait_for_function("!document.querySelector('#folders').textContent.includes('Kim')")
        assert stored() == {"Mia 2": []} and len(k.shown()) == 3 and not k.deleted
        assert not k.errors, k.errors


def test_explorer():
    """Two panes to sort pictures and folders by dragging or with keys."""
    with maindory() as k:
        page, press, asked = k.page, k.page.keyboard.press, []
        page.on("dialog", lambda d: asked.append(d.message))
        for text in ("Eins", "Zwei", "Drei", "Vier"):
            k.create(text)
        one, two, three, four = k.pictures
        k.stored["/userdata/picture-folders.json"] = {"Mia": [one], "Mia/Strand": [], "Wald": []}
        k.gallery()
        page.click("#explorerOpen")
        left, right = page.locator(".pane").nth(0), page.locator(".pane").nth(1)

        def row(pane, place):
            return pane.locator(f'[data-place="{place}"]')

        def tile(pane, name):
            return pane.locator(f'[data-name="{name}"]')

        def names(pane, only=""):
            return [x.get_attribute("data-name") for x in pane.locator(f".paneList > div{only}").all()]

        def stored(**wanted):
            wanted = {x.replace("__", "/"): sorted(y) for x, y in wanted.items()}
            page.wait_for_function("wanted => JSON.stringify(Object.entries(folders.all).map(([x, y]) => [x, [...y].sort()]).sort()) === JSON.stringify(Object.entries(wanted).sort())", arg=wanted)
            assert {x: sorted(y) for x, y in k.stored["/userdata/picture-folders.json"].items()} == wanted

        def undo():
            page.click("#explorerUndo")
            k.wait_text("#explorerInfo", "Rückgängig gemacht")
        assert names(left) == [four, three, two, one] and names(right) == [one] and right.locator("h3").inner_text() == "Mia 1 Bild"
        # Marking as in Windows; dragging one of them takes all along, an unmarked one goes alone
        row(left, "none").click()
        tile(left, four).click()
        tile(left, two).click(modifiers=["Shift"])
        tile(left, three).click(modifiers=["Control"])
        assert names(left, "[aria-selected=true]") == [four, two]
        tile(left, four).drag_to(row(left, "f:Mia/Strand"))
        stored(Mia=[one], Mia__Strand=[four, two], Wald=[])
        k.wait_text("#explorerInfo", "2 Bilder verschoben: Mia › Strand")
        assert names(left) == [three]
        tile(left, three).drag_to(right.locator(".paneList"))
        stored(Mia=[one, three], Mia__Strand=[four, two], Wald=[])
        assert names(right) == [three, one], "only what lies directly in it"
        # Back again, step by step, each to where it was
        row(left, "all").click()
        left.locator(".every").click()
        left.locator(".move").click()
        stored(Mia=[one, two, three, four], Mia__Strand=[], Wald=[])
        undo()
        stored(Mia=[one, three], Mia__Strand=[four, two], Wald=[])
        undo()
        undo()
        stored(Mia=[one], Mia__Strand=[], Wald=[])
        assert page.is_disabled("#explorerUndo")
        # Nothing goes to "Alle", no folder into itself
        tile(right, one).drag_to(row(right, "all"))
        row(left, "f:Mia").drag_to(row(left, "f:Mia/Strand"))
        page.wait_for_timeout(100)
        stored(Mia=[one], Mia__Strand=[], Wald=[])
        # A folder takes its pictures and subfolders along, and the other pane stays in it
        row(left, "f:Mia").drag_to(row(left, "f:Wald"))
        stored(Wald=[], Wald__Mia=[one], Wald__Mia__Strand=[])
        assert right.locator("h3").inner_text() == "Wald › Mia 1 Bild, 1 markiert" and names(right) == [one]
        row(right, "f:Wald/Mia").drag_to(row(right, "all"))
        stored(Wald=[], Mia=[one], Mia__Strand=[])
        # Folding
        row(left, "f:Mia").locator(".twist").click()
        assert row(left, "f:Mia/Strand").count() == 0 and row(right, "f:Mia/Strand").count() == 1
        row(left, "f:Mia").click()
        press("ArrowRight")
        assert row(left, "f:Mia/Strand").count() == 1
        # New, renamed and deleted with keys; the pictures survive
        page.evaluate("prompt = () => 'Kim'")
        press("F2")
        stored(Wald=[], Kim=[one], Kim__Strand=[])
        assert left.locator("h3").inner_text() == "Kim 1 Bild" and right.locator("h3").inner_text().startswith("Kim ")
        page.evaluate("prompt = () => 'Wald'")
        press("F2")
        page.wait_for_timeout(100)
        assert page.evaluate("folderNames()") == ["Kim", "Kim/Strand", "Wald"]
        k.stored["/userdata/picture-folders.json"]["Wald"] = []
        page.evaluate("prompt = () => 'Abend'")
        press("F7")
        stored(Wald=[], Kim=[one], Kim__Strand=[], Kim__Abend=[])
        assert left.locator("h3").inner_text() == "Kim › Abend 0 Bilder"
        row(left, "f:Kim").focus()
        page.keyboard.press("Enter")
        press("Delete")
        stored(Wald=[])
        assert len(asked) == 1 and "mit allen Unterordnern" in asked[0] and left.locator("h3").inner_text().startswith("Alle")
        # Pictures with keys, the bin and back
        tile(left, four).focus()
        press("Space")
        press("Shift+ArrowRight")
        assert names(left, "[aria-selected=true]") == [four, three]
        press("Enter")
        page.wait_for_selector("#zoom[open]")
        press("Escape")
        page.wait_for_selector("#zoom", state="hidden")
        assert page.is_visible("#explorer")
        press("Delete")
        page.wait_for_function("Object.keys(trash.all).length === 2")
        assert names(left) == [two, one] and len(asked) == 1 and not k.deleted
        page.wait_for_selector("#explorerUndo:enabled")  # the step is noted after the pictures are gone
        press("Control+z")
        page.wait_for_function("Object.keys(trash.all).length === 0")
        row(right, "f:Wald").click()
        tile(left, one).drag_to(row(left, "trash"))
        page.wait_for_function("Object.keys(trash.all).length === 1")
        row(left, "trash").click()
        tile(left, one).drag_to(right.locator(".paneList"))
        stored(Wald=[one])
        page.wait_for_function("Object.keys(trash.all).length === 0")
        # A failure is said here, not behind the window
        page.evaluate("folders.change = () => Promise.reject(), 0")
        tile(right, one).drag_to(row(right, "none"))
        k.wait_text("#explorerInfo", "nicht gespeichert")
        assert names(right) == [one]
        press("Escape")
        page.wait_for_selector("#explorer", state="hidden")
        assert page.evaluate("document.querySelector('#gallery').open")
        # Also while "Meine Bilder" is closed, which it is again afterwards; it starts with the chosen folder
        page.evaluate("document.querySelector('#gallery').open = false")
        page.reload()
        k.ready()
        k.stored["/userdata/page-settings.json"] = {"startFolder": "f:Wald"}
        page.click("#explorerOpen")
        page.wait_for_selector("#explorer[open]")
        assert left.locator("h3").inner_text() == "Wald 1 Bild" and names(left) == [one]
        page.click("#explorerClose")
        page.wait_for_function("!document.querySelector('#gallery').open && !document.querySelector('#thumbs').children.length")
        # Without the program the reason is shown instead of an empty window
        page.route("**/internal/files/output*", lambda route: route.abort())
        page.click("#explorerOpen")
        page.wait_for_function("document.activeElement.parentElement.id === 'gallery'")
        assert page.is_hidden("#explorer") and page.is_enabled("#explorerOpen") and "geladen" not in k.text("#galleryInfo")


def test_explorer_vergleichen():
    """Two marked pictures lie on each other, the older one left, with a border to move."""
    with maindory() as k:
        page = k.page
        old, new, other = made = [f"bild_2026-12-{day}_10-05-00_00001_.png" for day in (18, 20, 21)]
        for name, size, white in ((old, (400, 300), False), (new, (800, 600), True), (other, (300, 900), True)):
            k.pictures[name] = png(*size, white=white)
        page.click("#explorerOpen")
        left, right = page.locator(".pane").nth(0), page.locator(".pane").nth(1)
        tile = lambda pane, name: pane.locator(f'[data-name="{name}"]')
        button = left.locator(".versus")
        tile(left, new).click()
        assert button.is_disabled()
        tile(left, old).click(modifiers=["Control"])
        button.click()
        page.wait_for_function("[...document.querySelectorAll('#duo img')].every(x => x.naturalWidth)")
        shown = lambda: [next(x for x in made if x in y) for y in page.evaluate("[...document.querySelectorAll('#duo img')].map(x => decodeURIComponent(x.src))")]
        assert shown() == [old, new] and page.evaluate("document.activeElement.id") == "duoAt" and page.is_visible("#duoLine")
        page.wait_for_function("$('duo').style.getPropertyValue('--shape') > 1.3")
        a, b = [page.locator("#duo img").nth(i).bounding_box() for i in (0, 1)]
        assert a == b and abs(a["width"] / a["height"] - 4 / 3) < .01 and a["height"] <= 829, (a, b)
        at = lambda: page.evaluate("[$('duoAt').value, getComputedStyle(document.querySelectorAll('#duo div')[1]).clipPath]")
        assert at() == ["50", "inset(0px 0px 0px 50%)"], at()
        page.keyboard.press("ArrowRight")
        assert at()[0] == "50.5"
        page.mouse.move(a["x"] + a["width"] * .8, 300)
        page.mouse.down()
        page.mouse.move(a["x"] + a["width"] * .25, 300, steps=3)
        assert at() == ["25", "inset(0px 0px 0px 25%)"], at()
        assert page.evaluate("getSelection().type") != "Range", "marked pictures turn blue"
        page.mouse.move(0, 300)
        page.mouse.up()
        page.mouse.move(a["x"] + a["width"] * .6, 300)
        assert at()[0] == "0", "only while the button is held"
        # By itself to the right and back, until the border is moved by hand
        spot = lambda: page.evaluate("parseFloat($('duo').style.getPropertyValue('--at'))")
        page.evaluate("moveBorder(97)")
        page.click("#duoGlide")
        page.wait_for_function("Number($('duoAt').value) === 100")
        page.wait_for_function("Number($('duoAt').value) < 98")
        assert page.get_attribute("#duoGlide", "aria-pressed") == "true"
        page.mouse.click(a["x"] + a["width"] * .5, 300)
        here = spot()
        page.wait_for_timeout(200)
        assert abs(here - 50) < 1 and spot() == here and page.get_attribute("#duoGlide", "aria-pressed") == "false"
        page.click("#duoSwap")
        assert shown() == [new, old]
        page.click("#duoWay")
        assert page.is_hidden("#duoAt") and page.is_hidden("#duoLine")
        a, b = [page.locator("#duo img").nth(i).bounding_box() for i in (0, 1)]
        assert a["x"] + a["width"] <= b["x"]
        page.click("#duoWay")
        assert at()[0] == "50" and page.is_visible("#duoAt")
        page.click("#duoGlide")
        page.keyboard.press("Escape")
        page.wait_for_selector("#duo", state="hidden")
        assert page.is_visible("#explorer") and page.evaluate("gliding") == 0
        # One in each pane, with the key; the same one twice does not count
        tile(left, old).click()
        row = right.locator('[data-place="all"]')
        row.click()
        tile(right, old).click()
        assert right.locator(".versus").is_disabled()
        tile(right, other).click()
        page.keyboard.press("v")
        page.wait_for_selector("#duo[open]")
        assert shown() == [old, other]


def test_explorer_liste():
    """The list shows when each picture was made; its small picture opens the large one, the rest of the row marks."""
    with maindory() as k:
        page = k.page
        made = ["bild_2026-12-20_10-05-00_00001_.png", "bild_2026-12-19_09-30-00_00001_.png"]
        for name in (*made, "urlaub.png"):
            k.pictures[name] = png()
        page.click("#explorerOpen")
        left = page.locator(".pane").nth(0)

        def tile(name):
            return left.locator(f'[data-name="{name}"]')
        assert tile(made[0]).locator("> span").is_hidden()
        tile(made[0]).locator("img").click()
        assert tile(made[0]).get_attribute("aria-selected") == "true" and page.is_hidden("#zoom")
        page.click("#explorerView")
        assert k.text("#explorerView") == "Als Kacheln zeigen"
        assert [tile(x).inner_text().strip() for x in made] == ["20.12.2026, 10:05 Uhr", "19.12.2026, 09:30 Uhr"]
        page.wait_for_function("details.size === 3")
        assert tile("urlaub.png").inner_text().strip().endswith(" Uhr (Dateidatum)"), tile("urlaub.png").inner_text()
        # Beside the picture it marks, also with keys; on it the large view opens
        tile(made[1]).locator("> span").click()
        assert tile(made[1]).get_attribute("aria-selected") == "true" and tile(made[0]).get_attribute("aria-selected") == "false" and page.is_hidden("#zoom")
        tile(made[0]).locator("img").click(modifiers=["Control"])
        assert left.locator("[role=option][aria-selected=true]").count() == 2 and page.is_hidden("#zoom")
        tile(made[0]).locator("img").click()
        page.wait_for_selector("#zoom[open]")
        assert made[0] in page.evaluate("decodeURIComponent(document.querySelector('#zoomed').src)") and left.locator("[role=option][aria-selected=true]").count() == 2
        page.keyboard.press("Escape")
        page.wait_for_selector("#zoom", state="hidden")
        # Still the list after a reload
        page.reload()
        k.ready()
        page.click("#explorerOpen")
        assert tile(made[0]).locator("> span").is_visible()
        page.click("#explorerView")
        assert tile(made[0]).locator("> span").is_hidden()


def test_explorer_filter():
    """Pictures by day, newest or oldest first; each pane finds its own, and only what is shown can be marked."""
    with maindory() as k:
        page = k.page
        k.create("Ein Baum am See")
        k.create("Ein Haus")
        tree, house = k.pictures
        today = datetime.now()
        old = [f"bild_2026-11-0{day}_1{i}-00-00_00001_.png" for day, count in ((3, 2), (2, 5)) for i in range(count)]
        for name in old:
            k.pictures[name] = png()
        k.stored["/userdata/picture-folders.json"] = {"Mia": [house, old[0]]}
        k.stored["/userdata/favorites.json"] = {house: True}
        page.click("#explorerOpen")
        page.wait_for_function("details.size === 9")
        left, right = page.locator(".pane").nth(0), page.locator(".pane").nth(1)

        def names(pane, only=""):
            return [x.get_attribute("data-name") for x in pane.locator(f".paneList > div{only}").all()]

        def days(pane):
            return pane.locator(".day").all_inner_texts()
        marked = "[aria-selected=true]"
        first, second = [old[1], old[0]], old[:1:-1]
        assert days(left) == ["Heute 2 Bilder", "03.11.2026 2 Bilder", "02.11.2026 5 Bilder"], days(left)
        assert names(left) == [house, tree, *first, *second]
        assert page.evaluate("d => dayName(d)", (today - timedelta(days=1)).strftime("%Y-%m-%d")) == "Gestern" and page.evaluate("dayName('')") == "Ohne Datum"
        # A day marks its pictures, Ctrl adds another one or takes it away; dragging takes them along
        left.locator(".day").nth(1).click()
        assert names(left, marked) == first
        left.locator(".day").nth(0).click(modifiers=["Control"])
        assert names(left, marked) == [house, tree, *first]
        left.locator(".day").nth(0).click(modifiers=["Control"])
        assert names(left, marked) == first
        # Keys go from row to row, also over a heading
        left.locator(f'[data-name="{tree}"]').focus()
        page.keyboard.press("ArrowDown")
        assert names(left, marked) == [old[0]]
        page.keyboard.press("ArrowDown")
        assert names(left, marked) == [second[1]]
        page.keyboard.press("ArrowUp")
        page.keyboard.press("ArrowUp")
        assert names(left, marked) == [tree]
        # The search belongs to one pane, and keys typed there do nothing else
        search = left.locator(".byText")
        search.click()
        page.keyboard.type("baum see")
        assert names(left) == [tree] and left.locator("h3").inner_text() == "Alle 1 von 9 Bildern, 1 markiert" and len(names(right)) == 2
        page.keyboard.press("Control+a")
        page.keyboard.press("Delete")
        assert search.input_value() == "" and len(names(left)) == 9 and not k.stored.get("/userdata/picture-trash.json")
        # What is not shown is never marked or moved
        left.locator(".every").click()
        search.fill("haus")
        assert names(left, marked) == [house]
        left.locator(".clear").click()
        assert names(left, marked) == [house] and len(names(left)) == 9 and left.locator(".clear").is_hidden()
        # The other filters open on demand
        assert left.locator(".byStar").is_hidden()
        left.locator(".more").click()
        left.locator(".byStar").check()
        assert names(left) == [house] and left.locator(".more").inner_text() == "Filter (1)"
        left.locator(".byModel").select_option(KREA)
        assert names(left) == [house] and left.locator(".more").inner_text() == "Filter (2)"
        search.fill("gibt es nicht")
        assert names(left) == [] and "passt zum Filter" in left.locator(".paneList").get_attribute("data-empty")
        # Turned around; stays for the next time, the filter does not
        page.select_option("#explorerSort", label="Älteste zuerst")
        page.click("#explorerClose")
        page.reload()
        k.ready()
        page.click("#explorerOpen")
        page.wait_for_function("details.size === 9")
        assert names(left)[-1] == house and days(left)[-1] == "Heute 2 Bilder" and names(left)[0] == old[2]
        search.fill("haus")
        page.click("#explorerClose")
        page.click("#explorerOpen")
        page.wait_for_selector("#explorer[open]")
        assert search.input_value() == "" and len(names(left)) == 9


def test_explorer_aussortieren():
    """The large view puts pictures away one after the other and takes them back; the list says how a picture was made, the slider sets the size."""
    with maindory() as k:
        page = k.page
        k.create("Ein Baum am See")
        made, = k.pictures
        a, b, c = names = [f"bild_2026-12-20_1{i}-00-00_00001_.png" for i in (3, 2, 1)]
        for name in names:
            k.pictures[name] = png()
        k.stored["/userdata/favorites.json"] = {made: True}
        page.click("#explorerOpen")
        page.wait_for_function("details.size === 4")
        left = page.locator(".pane").nth(0)

        def tile(name):
            return left.locator(f'[data-name="{name}"]')

        def shown():
            return page.evaluate("new URL(document.querySelector('#zoomed').src).searchParams.get('filename')")

        def marked():
            return [x.get_attribute("data-name") for x in left.locator(".paneList > [aria-selected=true]").all()]
        # Tiles and small pictures of the list in the chosen size, also next time
        width = tile(a).locator("img").bounding_box()["width"]
        page.locator("#explorerSize").fill("192")
        assert tile(a).locator("img").bounding_box()["width"] > width * 1.5
        page.click("#explorerView")
        small = tile(a).locator("img").bounding_box()["width"]
        page.locator("#explorerSize").fill("64")
        assert tile(a).locator("img").bounding_box()["width"] < small / 2
        lines = tile(made).inner_text().split("\n")
        assert lines[0].startswith("★ ") and page.evaluate("n => shownModel(details.get(n).model)", made) in lines[1] and "Ein Baum am See" in lines[2], lines
        page.click("#explorerView")
        # Put away: the next one follows, the last one goes back to the one before
        tile(a).dblclick()
        page.wait_for_selector("#zoom[open]")
        assert shown() == a and k.text("#zoomInfo") == "Bild 2 von 4" and page.evaluate("document.activeElement.id") == "zoomClose", "Space must not put away"
        page.keyboard.press("ArrowRight")
        assert shown() == b
        page.keyboard.press("Delete")
        k.wait_text("#zoomInfo", "Bild 3 von 3 · In den Papierkorb")
        assert shown() == c and list(k.stored["/userdata/picture-trash.json"]) == [b]
        page.click("#zoomBin")
        k.wait_text("#zoomInfo", "Bild 2 von 2")
        assert shown() == a and sorted(k.stored["/userdata/picture-trash.json"]) == sorted([b, c])
        # Taken back in turn, each is shown again; then there is nothing left to take back
        page.keyboard.press("Control+z")
        k.wait_text("#zoomInfo", "Zurückgeholt")
        assert shown() == c
        page.keyboard.press("Control+z")
        k.wait_text("#zoomInfo", "Bild 3 von 4 · Zurückgeholt")
        assert shown() == b and not k.stored["/userdata/picture-trash.json"]
        page.keyboard.press("Control+z")
        # A failure stays on the picture and says so
        page.evaluate("window.change = trash.change, trash.change = () => Promise.reject(), 0")
        page.keyboard.press("Delete")
        k.wait_text("#zoomInfo", "nicht gespeichert")
        assert shown() == b
        page.evaluate("trash.change = window.change, 0")
        # The mark moves along, so the keys outside mean the picture seen last
        assert marked() == [a]
        page.keyboard.press("Escape")
        page.wait_for_function("!sifting")
        assert marked() == [b] and page.evaluate("document.activeElement.dataset.name") == b and page.is_hidden("#zoomBar")
        # In the bin the button brings back; the last one closes the view
        page.keyboard.press("Delete")
        page.wait_for_function("Object.keys(trash.all).length === 1")
        left.locator('[data-place="trash"]').click()
        tile(b).dblclick()
        assert k.text("#zoomBin") == "Wiederherstellen"
        page.click("#zoomBin")
        page.wait_for_selector("#zoom", state="hidden")
        page.wait_for_function("!sifting && !Object.keys(trash.all).length")
        # Elsewhere the large view stays as it was
        page.click("#explorerClose")
        page.reload()
        k.ready()
        page.evaluate("document.querySelector('#gallery').open = true")
        page.locator("#thumbs .enlarge").first.click()
        page.wait_for_selector("#zoom[open]")
        assert page.is_hidden("#zoomBar")
        page.keyboard.press("Delete")
        page.click("#zoomClose")
        assert not k.stored["/userdata/picture-trash.json"]
        page.click("#explorerOpen")
        assert page.input_value("#explorerSize") == "64"


def test_exportieren():
    """All pictures with their folders as real ones, readable; again into the same place only what is missing."""
    with maindory() as k:
        page = k.page
        for text in ("Eins", "Zwei", "Drei", "Vier"):
            k.create(text)
        one, two, three, four = k.pictures
        k.stored["/userdata/picture-folders.json"] = {"Mia: 1?": [one], "Mia: 1?/Strand": [two], "Leer.": []}
        k.stored["/userdata/picture-trash.json"] = {four: True}
        page.evaluate("() => { window.showDirectoryPicker = () => navigator.storage.getDirectory(); }")

        def files():
            found = page.evaluate("""async () => { const found = {}, walk = async (box, path) => { for await (const [name, x] of box) {
                if (x.kind === "directory") { found[path + name + "/"] = []; await walk(x, path + name + "/"); } else found[path + name] = [...new Uint8Array(await (await x.getFile()).arrayBuffer())]; } };
                await walk(await navigator.storage.getDirectory(), ""); return found; }""")
            return {x: bytes(y) for x, y in found.items()}

        def export(said):
            page.evaluate("document.querySelector('#explorerInfo').textContent = ''")
            page.click("#exportGo")
            k.wait_text("#explorerInfo", said)
            page.wait_for_function("!exporting")
        page.click("#explorerOpen")
        page.wait_for_selector("#explorer[open]")
        export("3 Bilder neu.")
        everything = {three: k.pictures[three], "Mia- 1-/": b"", "Mia- 1-/" + one: k.pictures[one], "Mia- 1-/Strand/": b"", "Mia- 1-/Strand/" + two: k.pictures[two], "Leer/": b""}
        assert files() == everything
        export("0 Bilder neu, 3 schon da.")
        assert files() == everything
        # Changed since then: both stay, and the third time nothing is added. An empty leftover is filled
        before, k.pictures[one] = k.pictures[one], k.pictures[one] + b"x"
        page.evaluate("async name => { const root = await navigator.storage.getDirectory(); await root.removeEntry(name); await root.getFileHandle(name, { create: true }); }", three)
        export("2 Bilder neu, 1 schon da.")
        everything |= {"Mia- 1-/" + one.replace(".png", " (2).png"): k.pictures[one]}
        assert files() == everything and before == everything["Mia- 1-/" + one]
        export("0 Bilder neu, 3 schon da.")
        # Stopped, with one that cannot be read, and with a full disk
        kept = k.pictures.pop(two)
        export("Nicht dabei: 1. 1×: Die Datei ist nicht mehr im Ordner.")
        k.pictures[two] = kept
        page.evaluate("full = FileSystemFileHandle.prototype.createWritable, FileSystemFileHandle.prototype.createWritable = async () => { throw new DOMException('', 'QuotaExceededError'); }, 0")
        page.evaluate("async name => (await navigator.storage.getDirectory()).removeEntry(name)", three)
        export("Export abgebrochen. Der Platz auf dem Laufwerk reicht nicht.")
        assert three not in files(), "no empty file that looks like a copy"
        page.evaluate("FileSystemFileHandle.prototype.createWritable = full, 0")
        page.evaluate("read = readPicture, readPicture = name => { document.querySelector('#exportGo').click(); return read(name); }, 0")
        export("Nicht dabei: 2.")
        assert k.text("#explorerInfo").startswith("Export abgebrochen. Unverschlüsselt")
        page.evaluate("readPicture = read, 0")
        assert k.text("#exportGo") == "Alle exportieren …"
        export("Export fertig.")
        assert files() == everything
        # Closed meanwhile, the result waits there
        page.click("#exportGo")
        page.evaluate("document.querySelector('#explorer').close()")
        page.wait_for_function("!exporting && !document.querySelector('#explorer').open")
        page.click("#explorerOpen")
        page.wait_for_selector("#explorer[open]")
        assert "3 schon da" in k.text("#explorerInfo") and page.is_visible("#explorerInfo")


def test_startordner():
    with maindory() as k:
        page, meer = k.page, "#folders button[data-tag='f:Meer']"
        k.create("Ein Baum")
        k.create("Ein Haus am Meer")
        tree, house = k.pictures
        k.stored["/userdata/picture-folders.json"] = {"Meer": [house]}
        k.gallery()
        assert k.shown() == [house, tree]
        page.dblclick(meer)
        page.wait_for_selector(meer + ".start")
        assert k.text(meer) == "Meer (1)" and "Startordner" in page.get_attribute(meer, "aria-label")
        page.click("#folders button[data-tag='all']")
        k.gallery()
        assert k.shown() == [house]
        page.reload()
        k.ready()
        page.wait_for_selector("#thumbs > div:not([hidden])")
        assert k.shown() == [house], "also after loading the page again"
        k.wait_text("#galleryInfo", "Neueste")
        page.evaluate("prompt = () => 'See'")
        page.click("#folderRename")
        page.wait_for_selector("#folders button[data-tag='f:See'].start")
        page.dblclick("#folders button[data-tag='all']")
        page.wait_for_function("!document.querySelector('#folders .start')")
        k.gallery()
        assert k.shown() == [house, tree]


def test_ordner_reihenfolge():
    """Folders are put in any order with the mouse or the keys; it lasts, and new ones go to the end."""
    with maindory() as k:
        page, settings = k.page, "/userdata/page-settings.json"
        chip = lambda x: page.locator(f"#folders button[data-tag='f:{x}']")

        def drag(name, target, right):
            box = chip(target).bounding_box()
            chip(name).drag_to(chip(target), target_position={"x": box["width"] - 4 if right else 4, "y": 8})
        wait = lambda *names: page.wait_for_function("names => JSON.stringify([...document.querySelectorAll('#folders button[data-tag^=\"f:\"]')].map(x => x.dataset.tag.slice(2))) === JSON.stringify(names)", arg=list(names))
        k.create("Ein Baum")
        k.stored["/userdata/picture-folders.json"] = {"Anna": list(k.pictures), "Berg": [], "Chor": [], "Dorf": [], "Anna/x": [], "Anna/y": []}
        k.gallery()
        wait("Anna", "Berg", "Chor", "Dorf")
        drag("Dorf", "Berg", False)
        wait("Anna", "Dorf", "Berg", "Chor")
        drag("Anna", "Chor", True)
        wait("Dorf", "Berg", "Chor", "Anna")
        assert k.stored[settings]["folderOrder"] == ["Dorf", "Berg", "Chor", "Anna"] and page.get_attribute("#folders button[data-tag='all']", "aria-pressed") == "true"
        assert not page.locator("#folders .before, #folders .after").count()
        assert page.evaluate("[...$('moveSelected').options].map(o => o.value).filter(x => x.startsWith('f:'))") == ["f:Anna", "f:Anna/x", "f:Anna/y", "f:Berg", "f:Chor", "f:Dorf"], "always by name"
        # The explorer goes by name, unless one's own order is chosen; that lasts
        tree = lambda: page.evaluate("[...document.querySelectorAll('.pane:first-child [data-place^=\"f:\"]')].map(x => x.dataset.place.slice(2))")
        page.click("#explorerOpen")
        assert tree() == ["Anna", "Anna/x", "Anna/y", "Berg", "Chor", "Dorf"]
        page.select_option("#explorerFolders", "own")
        assert tree() == ["Dorf", "Berg", "Chor", "Anna", "Anna/x", "Anna/y"] and page.evaluate("localStorage.explorerFolders") == "own"
        page.click("#explorerClose")
        # Not into another row, a click still opens
        chip("Anna").click()
        wait("Dorf", "Berg", "Chor", "Anna", "Anna/x", "Anna/y")
        drag("Anna/x", "Berg", True)
        drag("Anna/x", "Anna/y", True)
        wait("Dorf", "Berg", "Chor", "Anna", "Anna/y", "Anna/x")
        assert page.evaluate("[...$('folderInto').options].map(o => o.value).filter(x => x.startsWith('f:'))") == ["f:Berg", "f:Chor", "f:Dorf"]
        # Keys, a new name and a new folder
        chip("Chor").focus()
        page.keyboard.press("Control+ArrowLeft")
        wait("Dorf", "Chor", "Berg", "Anna", "Anna/y", "Anna/x")
        page.keyboard.press("Control+ArrowLeft")
        wait("Chor", "Dorf", "Berg", "Anna", "Anna/y", "Anna/x")
        page.evaluate("prompt = () => 'Zoo'")
        chip("Dorf").click()
        page.click("#folderRename")
        wait("Chor", "Zoo", "Berg", "Anna")
        page.evaluate("prompt = () => 'Aal'")
        page.click("#folderNew")
        wait("Chor", "Zoo", "Berg", "Anna", "Aal")
        # A colour of its own, which the new name keeps
        chip("Berg").click()
        page.evaluate("$('folderColor').value = '#e5484d'; $('folderColor').onchange()")
        page.wait_for_selector("#folders button.own[data-tag='f:Berg']")
        plain, tint = (chip(x).evaluate("x => getComputedStyle(x).backgroundColor") for x in ("Chor", "Berg"))
        assert plain != tint and k.stored[settings]["folderColors"] == {"Berg": "#e5484d"} and page.locator("#folders .own").count() == 1
        page.evaluate("prompt = () => 'Fels'")
        page.click("#folderRename")
        page.wait_for_selector("#folders button.own[data-tag='f:Fels']")
        wait("Chor", "Zoo", "Fels", "Anna", "Aal")
        page.evaluate("prompt = () => 'Berg'")
        page.click("#folderRename")
        page.wait_for_selector("#folders button.own[data-tag='f:Berg']")
        page.click("#folderPlain")
        page.wait_for_function("!document.querySelector('#folders .own')")
        assert k.stored[settings]["folderColors"] == {} and page.is_hidden("#folderPlain")
        # A hidden private folder keeps its place
        k.stored["/userdata/private-folders.json"] = {"folders": ["Zoo"], "hidden": True}
        page.reload()
        k.ready()
        k.gallery()
        wait("Chor", "Berg", "Anna", "Aal")
        drag("Aal", "Chor", False)
        wait("Aal", "Chor", "Berg", "Anna")
        assert k.stored[settings]["folderOrder"][-5:] == ["Aal", "Chor", "Zoo", "Berg", "Anna"], k.stored[settings]


def test_private_ordner():
    """Hidden everywhere, also after a restart; showing them again asks for the start password."""
    with maindory() as k:
        page, press, asked = k.page, k.page.keyboard.press, []
        page.on("dialog", lambda d: asked.append(d.message))
        for text in ("Eins", "Zwei", "Drei", "Vier"):
            k.create(text)
        one, two, three, four = k.pictures
        folders, private = "/userdata/picture-folders.json", "/userdata/private-folders.json"
        k.stored[folders] = {"Geheim": [one], "Geheim/Tief": [two], "Wald": [], "Wald/Haus": [three]}
        k.stored["/userdata/picture-trash.json"] = {two: True}
        k.stored["/userdata/page-settings.json"] = {"startFolder": "f:Geheim"}
        button, row = ".pane:first-child .lock", lambda place: page.locator(f'.pane:first-child [data-place="{place}"]')
        press("Alt+p")
        page.wait_for_timeout(200)
        assert "Noch ist nichts als privat markiert" in asked.pop() and private not in k.stored

        # Marked in the explorer; what lies below belongs to it
        k.gallery()
        page.click("#explorerOpen")
        assert page.get_attribute(button, "aria-pressed") == "false"
        page.click(button)
        k.wait_text("#explorerInfo", "jetzt privat")
        assert k.stored[private] == {"folders": ["Geheim"]} and row("f:Geheim").locator(".shut").is_visible() and row("f:Geheim/Tief").locator(".shut").is_visible() and row("f:Wald").locator(".shut").is_hidden()
        row("f:Geheim/Tief").click()
        assert page.is_disabled(button) and "Geheim" in page.get_attribute(button, "title")
        row("f:Wald/Haus").click()
        page.click(button)
        page.wait_for_function("privateNames().length === 2")

        # Hidden at once; the explorer stays open and nothing in it names them
        press("Alt+p")
        page.wait_for_function("folderNames().length === 1")
        page.wait_for_function("!document.querySelector('#explorer').innerText.includes('Geheim')")
        saved = lambda: page.evaluate("navigator.locks.request('mAIndory-private-folders.json', () => {})")  # hidden first, then saved
        saved()
        assert k.stored[private]["hidden"] and page.is_visible("#explorer") and page.is_hidden(button)
        assert page.evaluate("pictures") == [four] and row("trash").locator(".number").inner_text() == "0"
        # Nothing hidden can be lost by accident, and its name is taken
        row("f:Wald").click()
        kept = json.dumps(k.stored[folders])
        press("Delete")
        k.wait_text("#explorerInfo", "Zahnrad")
        page.evaluate("prompt = () => 'geheim'")
        row("all").click()
        press("F7")
        assert "gibt es schon" in asked.pop() and not asked and json.dumps(k.stored[folders]) == kept
        page.click("#explorerClose")
        page.click("#settingsOpen")
        assert page.is_visible("#privateBox")
        page.click("#settingsClose")

        # Also after a restart, although one of them is the first folder to open
        page.reload()
        k.ready()
        page.wait_for_selector("#thumbs > div:not([hidden])")
        assert k.shown() == [four] and "Geheim" not in page.inner_html("#gallery") and page.locator("#folders").inner_text().split("\n")[0] == "Alle (1)"
        assert page.evaluate("listPictures()") == [four]

        # Showing again needs the password, if there is one
        k.password = "geheim1"
        press("Alt+p")
        page.wait_for_selector("#reveal[open]")
        page.fill("#revealPassword", "falsch")
        press("Enter")
        k.wait_text("#revealInfo", "stimmt nicht")
        assert k.stored[private]["hidden"] and k.shown() == [four]
        page.fill("#revealPassword", "geheim1")
        press("Enter")
        page.wait_for_selector("#reveal", state="hidden")
        page.wait_for_function("document.querySelectorAll('#thumbs > div').length === 4")
        assert "hidden" not in k.stored[private] and k.shown() == [four, three, one] and page.input_value("#revealPassword") == ""

        # The large view, the form, the tools and the last result go along
        page.click(f'#thumbs > div[data-name="{one}"] .open')
        page.wait_for_selector("#reuseBox:not([hidden])")
        page.click("#toTools")
        page.wait_for_selector("#toolShown .picked")
        page.click(f'#thumbs > div[data-name="{one}"] .open')
        page.wait_for_selector("#reuseBox:not([hidden])")
        page.click("#toEdit") if page.is_visible("#toEdit") else page.evaluate("handOver('photo').then(() => $('photo').onchange())")
        page.wait_for_function("document.querySelector('#photo').files.length")
        page.evaluate("name => addResult({ url: pictureUrl(name), seed: '1', note: '' })", one)
        page.click(f'#thumbs > div[data-name="{one}"] .open')
        page.wait_for_selector("#reuseBox:not([hidden])")
        press("Alt+p")
        page.wait_for_selector("#viewer", state="hidden")
        page.wait_for_function("!document.querySelector('#photo').files.length && !document.querySelector('#toolFiles').files.length")
        assert page.is_hidden("#link") and k.shown() == [four]
        assert not page.evaluate("name => [...document.images].some(x => x.src.includes(encodeURIComponent(name)))", one)

        # A second window follows
        other = page.context.new_page()
        other.route("**/*", k.answer)
        other.goto(page.url)
        other.wait_for_function("document.querySelectorAll('#thumbs > div').length === 1")
        k.password = ""
        press("Alt+p")
        other.wait_for_function("document.querySelectorAll('#thumbs > div').length === 4")
        other.close()

        # The mark goes along with another name, and goes with the folder
        page.evaluate("confirm = x => { window.question = x; return true; }")
        page.evaluate("renameFolder('Geheim', 'Wald/Neu')")
        page.wait_for_function("privateNames().join() === 'Wald/Haus,Wald/Neu'")
        assert k.stored[folders]["Wald/Neu/Tief"] == [two]
        page.evaluate("deleteFolder('Wald')")
        page.wait_for_function("!privateNames().length")
        assert "nicht mehr privat" in page.evaluate("question") and k.stored[private] == {"folders": []}

        # If the list cannot be read, better no pictures at all
        page.evaluate("() => { privacy.load = () => Promise.reject(new Error()); }")
        page.evaluate("document.querySelector('#gallery').open = false")
        page.wait_for_function("!document.querySelector('#thumbs').children.length")
        page.evaluate("document.querySelector('#gallery').open = true")
        k.wait_text("#galleryInfo", "nicht laden")
        assert k.shown() == []


def test_privates():
    """LoRAs, models and presets hide with the same key, and come back as they were."""
    with maindory() as k:
        page, press, private = k.page, k.page.keyboard.press, "/userdata/private-folders.json"
        saved = lambda: page.evaluate("navigator.locks.request('mAIndory-private-folders.json', () => {})")
        k.stored["/userdata/lora-names.json"] = {"zweite.safetensors": "Geheimperson"}
        k.stored["/userdata/lora-tags.json"] = {"zweite.safetensors": ["Heimlich"]}
        k.clear()
        tick(k, "zweite.safetensors", "0.7")
        tick(k, "stil.safetensors")
        page.select_option("#model", REBUILT)
        k.create("Ein Baum")
        made = list(k.pictures)[-1]

        # Marked with the pencil; one model has to stay
        page.click('.lora[data-name="zweite.safetensors"] .edit')
        page.check("#filePrivate")
        k.wait_text("#filePrivateInfo", "Gespeichert")
        page.click("#tagClose")
        assert page.locator('.lora[data-name="zweite.safetensors"] .shut').is_visible() and not page.locator('.lora[data-name="stil.safetensors"] .shut').count()
        page.click("#modelName")
        page.check("#filePrivate")
        k.wait_text("#filePrivateInfo", "Gespeichert")
        others = [x for x in page.evaluate("[...$('model').options].map(o => o.value)") if x != KREA]
        k.stored[private]["models"] = others
        page.evaluate("privacy.load()")
        page.click("#tagClose")
        page.evaluate("openEditor($('model').options[[...$('model').options].findIndex(o => o.value === '" + KREA + "')].value, true)")
        page.click("#filePrivate")
        k.wait_text("#filePrivateInfo", "muss sichtbar bleiben")
        assert not page.is_checked("#filePrivate")
        k.stored[private]["models"] = [REBUILT]
        page.evaluate("privacy.load()")
        page.click("#tagClose")
        # A preset with its window; the other one stays
        page.evaluate("prompt = () => 'Offen'")
        page.click("#setupSave")
        k.wait_text("#setupInfo", "Gespeichert")
        page.fill("#scene", "Ein geheimer Text")
        page.evaluate("prompt = () => 'Geheimrezept'")
        page.click("#setupSave")
        page.wait_for_function("shownSetup === 'Geheimrezept'")
        page.click("#setupOpen")
        page.check("#setupPrivate")
        page.click("#setupForm .primary")
        k.wait_text("#setupEditInfo", "Gespeichert")
        page.wait_for_function("isMarked('setups', 'Geheimrezept')")
        page.click("#setupClose")
        assert k.stored[private] == {"loras": ["zweite.safetensors"], "models": [REBUILT], "setups": ["Geheimrezept"]}, k.stored[private]

        # Hidden: nowhere on the page, the rest goes on working
        k.gallery(made)
        assert "Geheimperson" in k.text("#facts")
        press("Escape")
        page.click("#setupOpen")
        page.wait_for_selector("#setupEdit[open]")
        press("Alt+p")
        page.wait_for_function("privacy.all.hidden && !document.querySelector('dialog[open]')")
        saved()
        colour = lambda: page.evaluate("getComputedStyle(document.querySelector('h1')).color")
        assert colour() == "rgb(207, 31, 120)", colour()
        gone = ("Geheim", "geheim", "Heimlich", "zweite.safetensors", "umbau_krea")

        def unseen():
            """Neither read nor in a field, a choice or a tooltip."""
            seen = page.evaluate("""document.body.innerText + [...document.body.querySelectorAll('*')].filter(x => x.checkVisibility())
                .map(x => [x.title, x.ariaLabel, x.matches('textarea, input') ? x.value : '', x.matches('select') ? x.innerHTML.replace(/value="[^"]*"/g, '') : ''].join()).join()""")
            for text in gone:
                assert text not in seen, seen[max(0, seen.find(text) - 200):][:300]
        unseen()
        assert k.value("#model") != REBUILT and page.evaluate("chosenLoras().map(x => x.name)") == ["stil.safetensors"]
        page.click(f'#thumbs > div[data-name="{made}"] .open')
        page.wait_for_selector("#reuseBox:not([hidden])")
        assert "Private LoRA" in k.text("#facts") and "Privates Modell" in k.text("#facts") and "Geheimperson" not in k.text("#facts") and "zweite" not in k.text("#facts")
        unseen()
        page.click("#close")
        for button, close in (("#browserOpen", "#browserClose"), ("#setupOpen", "#setupClose")):
            page.click(button)
            page.wait_for_selector("dialog[open]")
            page.wait_for_timeout(300)
            unseen()
            page.click(close)
        # Its name is taken, without a word about more
        kept = json.dumps(k.stored["/userdata/setups.json"])
        page.evaluate("prompt = () => 'geheimrezept'")
        page.click("#setupSave")
        k.wait_text("#setupInfo", "gibt es schon")
        assert json.dumps(k.stored["/userdata/setups.json"]) == kept

        # Back as it was
        press("Alt+p")
        page.wait_for_function("!privacy.all.hidden && document.querySelectorAll('#setup option').length === 3")
        page.wait_for_function("chosenLoras().some(x => x.name === 'zweite.safetensors' && x.strength === .7)")
        assert k.value("#scene") == "Ein geheimer Text" and k.value("#setup") == "Geheimrezept" and k.value("#model") == REBUILT and page.locator(f'#model option[value="{REBUILT}"]').count() == 1

        # Also after a restart and after "Zurücksetzen"
        press("Alt+p")
        page.wait_for_function("privacy.all.hidden")
        saved()
        page.reload()
        k.ready()
        look = "[loraRow('zweite.safetensors'), modelOption('" + REBUILT + "')].filter(Boolean).length + [...$('setup').options].filter(o => o.value === 'Geheimrezept').length"
        page.wait_for_function("document.querySelectorAll('#setup option').length === 2")
        assert page.evaluate(look) == 0 and colour() == "rgb(207, 31, 120)"
        k.clear()
        assert page.evaluate(look) == 0 and page.evaluate("[...$('model').options].filter(o => o.defaultSelected).length") == 1
        press("Alt+p")
        page.wait_for_function(f"({look}) === 3")
        assert colour() == "rgb(109, 59, 199)", colour()
        assert page.evaluate("loraRows().length") == len(set(x.get_attribute("data-name") for x in page.query_selector_all(".lora")))

        # A photo chosen meanwhile also locks what comes back
        page.select_option("#model", REBUILT)
        press("Alt+p")
        page.wait_for_function("privacy.all.hidden")
        saved()
        page.set_input_files("#photo", file("foto.png", png(1024, 1024)))
        k.wait_text("#origin", "gesperrt")
        press("Alt+p")
        page.wait_for_function(f"!privacy.all.hidden && modelOption('{REBUILT}')")
        assert page.evaluate(f"modelOption('{REBUILT}').disabled && $('loras').disabled") and k.value("#model") != REBUILT
        page.click(".picked button[data-field=photo]")
        page.wait_for_function(f"!modelOption('{REBUILT}').disabled")

        # Another name keeps the mark, deleting drops it
        page.select_option("#setup", "Geheimrezept")
        page.click("#setupOpen")
        page.fill("#setupName", "Neu")
        page.click("#setupForm .primary")
        page.wait_for_function("marksOf('setups').join() === 'Neu'")
        page.click("#setupDrop")
        page.wait_for_function("!marksOf('setups').length")


def test_auslagern():
    """Files move between the two model folders, with an arrow for each direction."""
    with maindory() as k:
        page = k.page
        arrow = lambda name: page.locator(f'#browser .card[data-name="{name}"] .move')
        page.click("#browserOpen")
        page.wait_for_selector("#browser .card")
        assert not page.locator("#browser .move").count(), "without a second folder"
        page.click("#browserClose")
        k.storage = {"second": "D:\\Modelle", "places": {"loras": {"zweite.safetensors": True}, "models": {KREA: False}}}
        k.clear()
        page.select_option("#model", KREA)
        page.click("#browserOpen")
        page.wait_for_selector("#browser .move")
        assert page.locator("#browser .move").count() == 2, "only what can move"
        beside = "name => name.getBoundingClientRect().right - name.parentNode.getBoundingClientRect().right"
        assert abs(page.locator("#browserLoras .card .name").first.evaluate(beside)) < 1, "the symbols leave the name its whole line"
        assert arrow(KREA).get_attribute("title") == "Auslagern nach D:\\Modelle" and arrow("zweite.safetensors").get_attribute("title") == "Zurückholen aus D:\\Modelle"
        run = {"running": True, "done": 2 ** 30, "total": 2 ** 32, "error": ""}
        k.moves = [run, run, {**run, "running": False}]
        arrow(KREA).click()
        k.wait_text("#browserInfo", "ausgelagert … 1,0 von 4,0 GB")
        assert arrow(KREA).is_disabled() and arrow("zweite.safetensors").is_disabled()
        k.wait_text("#browserInfo", "liegt jetzt in D:\\Modelle")
        assert k.posts[-1] == ("move", {"name": KREA, "model": True}) and arrow(KREA).get_attribute("title").startswith("Zurückholen") and k.value("#model") == KREA
        k.moves = [{**run, "running": False, "error": "Kein Platz."}]
        arrow("zweite.safetensors").click()
        k.wait_text("#browserInfo", "Kein Platz.")
        assert arrow("zweite.safetensors").get_attribute("title").startswith("Zurückholen") and arrow("zweite.safetensors").is_enabled()
        k.moves = [{**run, "running": False}]
        arrow("zweite.safetensors").click()
        k.wait_text("#browserInfo", "wieder im eingebauten Ordner")
        assert k.posts[-1] == ("move", {"name": "zweite.safetensors", "model": False}) and arrow("zweite.safetensors").get_attribute("title").startswith("Auslagern")


def test_kopieren():
    with maindory() as k:
        k.create("Ein Baum")
        k.create("Ein Haus")
        one, two = k.pictures
        # The browser's own private folder stands in for the one a person would choose
        k.page.evaluate("() => { window.showDirectoryPicker = () => navigator.storage.getDirectory(); }")

        def files():
            return k.page.evaluate("""async () => { const found = {}; for await (const [name, x] of await navigator.storage.getDirectory()) found[name] = [...new Uint8Array(await (await x.getFile()).arrayBuffer())]; return found; }""")
        k.gallery()
        for name in (one, two):
            k.page.hover(f'#thumbs > div[data-name="{name}"]')
            k.page.check(f'#thumbs > div[data-name="{name}"] [type=checkbox]')
        k.page.click("#copySelected")
        k.wait_text("#deleteInfo", "2 Bilder sind unverschlüsselt")
        assert {x: bytes(y) for x, y in files().items()} == k.pictures
        k.gallery(one)
        k.page.click("#copyShown")
        k.wait_text("#viewerInfo", "1 Bild ist")
        assert set(files()) == {one, two, one.replace(".png", " (2).png")}, "nothing is overwritten"
        k.page.evaluate("() => { window.showDirectoryPicker = async () => { throw new DOMException('', 'AbortError'); }; }")
        k.page.evaluate("document.querySelector('#viewerInfo').hidden = true")
        k.page.click("#copyShown")
        assert k.page.is_hidden("#viewerInfo") and k.page.is_enabled("#copyShown")


def test_alle_auswaehlen():
    with maindory() as k:
        for text in ("Ein Baum", "Ein Haus am Meer", "Ein Boot am Meer"):
            k.create(text)
        tree, house, boat = k.pictures
        k.gallery()
        ticks = "[...document.querySelectorAll('#thumbs :checked')].map(x => x.closest('div').dataset.name)"
        k.page.fill("#byText", "meer")
        k.wait_text("#galleryInfo", "2 von 3")
        k.page.check(f'#thumbs > div[data-name="{boat}"] input')
        assert k.text("#selectAll") == "Alle 2"
        k.page.click("#selectAll")
        assert k.page.evaluate(ticks) == [boat, house] and k.text("#selected") == "2 ausgewählt" and k.page.is_hidden("#selectAll"), "nothing that is not shown"
        k.page.fill("#byText", "")
        k.wait_text("#galleryInfo", "3 Bilder")
        assert k.text("#selectAll") == "Alle 3"
        k.page.fill("#byText", "baum")
        k.wait_text("#galleryInfo", "1 von 3")
        assert k.page.evaluate(ticks) == [] and k.page.is_hidden("#selection")


def test_leiste():
    with maindory() as k:
        k.create("Ein Baum")
        k.create("Ein Haus")
        k.gallery()
        k.page.evaluate("() => { document.querySelector('#shareSelected').hidden = false; }")  # the longest it gets
        for name in k.pictures:
            k.page.hover(f'#thumbs > div[data-name="{name}"]')
            k.page.check(f'#thumbs > div[data-name="{name}"] [type=checkbox]')

        k.page.evaluate("() => { Object.assign(document.querySelector('#selectAll'), { hidden: false, textContent: 'Alle 494' }); }")

        def bar(width):
            k.page.set_viewport_size({"width": width, "height": 900})
            k.page.wait_for_function("width => innerWidth === width", arg=width)
            k.page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")  # the resize event comes with the next frame
            return k.page.evaluate("""() => { const bar = document.querySelector("#selection"), all = [...bar.children].filter(x => x.offsetParent), middle = all.map(x => { const r = x.getBoundingClientRect(); return Math.round((r.top + r.bottom) / 2); });
                return [Math.max(...middle) - Math.min(...middle) < 4, parseFloat(getComputedStyle(bar).fontSize), all.at(-1).getBoundingClientRect().right <= bar.getBoundingClientRect().right + 1, document.documentElement.scrollWidth <= innerWidth]; }""")
        sizes = []
        for width in (1900, 1517, 1300):
            row, size, inside, fits = bar(width)
            assert row and inside and fits, (width, size)
            sizes.append(size)
        assert sizes[0] >= 13 and sizes == sorted(sizes, reverse=True) and sizes[-1] < 14, sizes
        assert bar(390)[1:] == [14, True, True]
        assert bar(1900)[:2] == [True, sizes[0]], "grows again"


def test_texte_vorab():
    """Different texts are read in one job before the first picture, with the very same nodes the pictures use."""
    with maindory() as k:
        page = k.page
        page.evaluate("for (const x of ['#scenesFold', '#exact']) document.querySelector(x).open = true")
        page.fill("#scenes", "am Strand\nim Wald\nam See")
        page.fill("#count", "2")
        k.create("Ein Hund", jobs=6)  # a program without the option forgets them, so nothing is read ahead

        k.options = ["--cache-ram", "3", "6"]
        k.spoken = "[[tensor]]"
        first, *made = k.create("Eine Katze", jobs=7)
        texts = [x["inputs"]["text"] for x in first.values() if x["class_type"] == "CLIPTextEncode"]
        assert texts == ["Eine Katze, am Strand", "Eine Katze, im Wald", "Eine Katze, am See"] and sum(x["class_type"] == "CLIPLoader" for x in first.values()) == 1, first
        assert {x["class_type"] for x in first.values()} == {"CLIPLoader", "CLIPTextEncode", "PreviewAny"} and first["save"]["class_type"] == "PreviewAny"
        for g in made:  # found again by class and values; nothing else changes in the pictures
            assert g["clip"] == first["clip"] and g["prompt"] in first.values() and not any(x["class_type"] == "PreviewAny" for x in g.values())
        assert len({g["prompt"]["inputs"]["text"] for g in made}) == 3 and k.text("#status").startswith("Fertig, 6 von 6")

        # Only one text: nothing to gain, also with a negative one
        page.fill("#scenes", "")
        k.create("Eine Katze", jobs=2)
        page.select_option("#model", SDXL)
        page.fill("#negative", "unscharf")
        k.create("Eine Katze", jobs=2)
        page.fill("#scenes", "am Strand\nim Wald")
        page.fill("#count", "1")
        first, *made = k.create("Eine Katze", jobs=3)
        assert sum(x["class_type"] == "CLIPTextEncode" for x in first.values()) == 3 and all(g["prompt"] in first.values() for g in made), first

        # Cancelled while reading: no picture. If reading fails, the pictures are made as before
        before = len(k.jobs)
        k.running = True
        real, k.history = k.history, lambda number: {}
        page.click("#go")
        k.wait_text("#status", "Alle Texte werden vorab gelesen")
        assert page.is_hidden("#stop")
        page.click("#cancel")
        k.running = False
        k.wait_text("#status", "Abgebrochen")
        assert len(k.jobs) == before + 1
        k.history = lambda number: real(number) if k.jobs[int(number)]["save"]["class_type"] != "PreviewAny" else {number: {"outputs": {}, "status": {"messages": [["execution_error", {"exception_message": "x"}]]}}}
        k.create("Eine Katze", jobs=3)
        assert k.text("#status").startswith("Fertig, 2 von 2")

        # A picture as template: as before
        k.history = real
        page.select_option("#model", KREA)
        page.set_input_files("#photo", file("foto.png", png()))
        k.create("Eine Katze", jobs=2)


def test_video():
    """A video from a picture: only from one made of text, in the shape of the picture, and shown among the pictures."""
    with maindory() as k:
        page = k.page
        k.page.select_option("#format", "9:16")
        k.create("Eine Frau am Strand")
        name, = k.pictures
        k.pictures["foto.png"] = png()
        k.gallery("foto.png")
        page.click("#toVideo")
        k.wait_text("#viewerInfo", "ganz aus Text")
        assert not page.is_visible("#filmer")
        page.click("#close")

        def film(**chosen):
            k.gallery(name)
            page.keyboard.press("v")
            page.wait_for_selector("#filmer[open]")
            for field, value in chosen.items():
                page.fill("#" + field, value) if field == "filmOwn" else page.select_option("#" + field, value)
            if "filmLength" in chosen:
                page.check("#filmFast")
            page.click("#filmGo")
            k.wait_text("#status", "Fertig")
            return k.jobs[-1]
        g = film()
        assert g["latent"]["inputs"]["length"] == 49 and (g["latent"]["inputs"]["width"], g["latent"]["inputs"]["height"]) == (480, 832), g["latent"]
        assert g["photo"]["inputs"]["image"] == f"{name} [output]" and g["prompt"]["inputs"]["text"].startswith("The person walks") and "camera is fixed" in g["prompt"]["inputs"]["text"]
        assert "cache" not in g and model_chain(g) == ["ModelSamplingSD3"] and g["save"]["class_type"] == "SaveVideo"
        made = [x for x in k.pictures if x.endswith(".mp4")][0]
        assert page.is_visible("#resultFilm") and page.is_hidden("#result") and re.search(r"64 × 96 · in \d+ s erstellt · Geht auf die Kamera zu$", k.text("#caption")), k.text("#caption")
        page.click("#link")
        page.wait_for_function("document.querySelector('#zoomedFilm').videoWidth === 64 && !document.querySelector('#zoomedFilm').paused")
        assert page.is_hidden("#zoomed")
        page.click("#zoomClose")
        page.wait_for_function("!document.querySelector('#zoomedFilm').hasAttribute('src')")
        page.click("#again")
        page.wait_for_function("document.querySelectorAll('#variants button').length === 2 && !working")
        assert k.jobs[-1]["sample"]["inputs"]["seed"] != g["sample"]["inputs"]["seed"] and k.jobs[-1]["prompt"] == g["prompt"]

        # Own words are translated like a prompt; the large one may save steps
        page.evaluate("translate = async text => text && text + ' (en)'")
        assert not page.is_checked("#english")  # videos do not ask for it
        g = film(filmMotion="", filmOwn="Sie dreht sich um", filmLength="full")
        assert g["prompt"]["inputs"]["text"].startswith("Sie dreht sich um (en).") and model_chain(g) == ["ForecastCache", "ModelSamplingSD3"]
        assert g["latent"]["inputs"]["length"] == 121 and (g["latent"]["inputs"]["width"], g["latent"]["inputs"]["height"]) == (704, 1248), g["latent"]

        # From the text of the form alone: no picture, one of the two shapes of the makers, and the motion may be in the text
        page.fill("#scene", " ")
        page.click("#filmText")
        assert not page.is_visible("#filmer") and "Schreib zuerst" in k.text("#status")
        page.fill("#scene", "Ein Schiff im Sturm {Szene}")
        style = page.evaluate("document.querySelector('#style').selectedIndex = 1, document.querySelector('#style').value")

        def told(**chosen):
            page.click("#filmText")
            page.wait_for_selector("#filmer[open]")
            for field, value in chosen.items():
                page.fill("#" + field, value) if field == "filmOwn" else page.select_option("#" + field, value)
            page.click("#filmGo")
            k.wait_text("#status", "Fertig")
            return k.jobs[-1]
        g = told(filmLength="preview")
        assert "photo" not in g and "start_image" not in g["latent"]["inputs"] and (g["latent"]["inputs"]["width"], g["latent"]["inputs"]["height"]) == (480, 832), g["latent"]
        assert g["prompt"]["inputs"]["text"] == f"Ein Schiff im Sturm (en). Style: {style}. The camera is fixed and does not move. Natural, smooth movement.", g["prompt"]
        g = told(filmShape="16:9", filmMotion="", filmOwn="Es kippt", filmLength="full")
        assert (g["latent"]["inputs"]["width"], g["latent"]["inputs"]["height"]) == (1280, 704) and ". Es kippt (en). The camera is" in g["prompt"]["inputs"]["text"], g["prompt"]
        g = told(filmMotion="Gentle waves roll in and flow back again.")
        assert g["prompt"]["inputs"]["text"].startswith("Ein Schiff im Sturm (en). Style: ") and "Gentle waves" in g["prompt"]["inputs"]["text"]
        k.gallery()
        page.click(f'#thumbs > div[data-name="{[x for x in k.pictures if x.endswith(".mp4")][-1]}"] .open')
        k.wait_text("#facts", "Ein Schiff im Sturm")
        assert "Vorlage" not in k.text("#facts")
        page.click("#close")
        g = film(filmMotion="Gentle waves roll in and flow back again.", filmLength="preview")
        assert "photo" in g and "Schiff" not in g["prompt"]["inputs"]["text"] and page.locator("#filmMotion option[value=text]").count() == 0

        # Among the pictures: details and folders, but no tools for pictures, and never a source for a new one
        k.gallery()
        page.click(f'#thumbs > div[data-name="{made}"] .open')
        k.wait_text("#facts", "2 Sekunden")
        k.wait_text("#facts", "64 × 96")
        assert "The person walks" in k.text("#facts") and name in k.text("#facts") and "色" not in k.text("#facts")
        assert page.is_visible("#film") and all(page.is_hidden(x) for x in ("#shown", "#reuseBox", "#toJpg", "#toTools")) and page.is_visible("#send")
        while not page.is_disabled("#older"):
            page.click("#older")
        page.wait_for_function("document.querySelector('#shown').naturalWidth > 64")
        assert page.is_hidden("#film") and page.is_visible("#shown") and page.evaluate("!document.querySelector('#film').hasAttribute('src')")
        page.click("#close")
        page.check(f'#thumbs > div[data-name="{made}"] [type=checkbox]')
        page.check(f'#thumbs > div[data-name="{name}"] [type=checkbox]')
        assert all(page.is_hidden(x) for x in ("#toolsSelected", "#trainSelected", "#duoSelected", "#pairSelected")) and page.is_visible("#copySelected")
        page.click("#unselect")
        page.evaluate("void askPicture('x', pictures)")
        assert page.locator("#pickerList button").count() == 2 and page.locator('#pickerList [aria-label$=".mp4"]').count() == 0
        page.click("#pickerClose")
        page.evaluate(f"openZoom(pictureUrl({json.dumps(made)}))")
        page.wait_for_function("document.querySelector('#zoomedFilm').videoWidth === 64")
        page.click("#zoomClose")
        k.failure = "out of memory"
        k.gallery(name)
        page.click("#toVideo")
        page.click("#filmGo")
        k.wait_text("#status", "Das Video konnte nicht erstellt werden. Der Speicher")
    with maindory(missing=("wan2.2_vae.safetensors",)) as k:
        k.create("Ein Baum")
        k.gallery(*k.pictures)
        assert k.page.is_hidden("#toVideo") and k.page.is_hidden("#filmText")


def test_trainingsbilder():
    """From one invented figure to pictures with captions; nothing of the kind for photos."""
    with maindory() as k:
        page = k.page
        k.create("Ein Mann in Badehose")
        name, = k.pictures
        k.pictures["foto.png"] = png()
        k.gallery("foto.png")
        page.click("#toSeries")
        k.wait_text("#viewerInfo", "nicht mit Fotos")
        assert not page.evaluate("document.querySelector('#photo').files.length")
        page.click("#close")
        page.select_option("#model", SDXL)  # cannot use pictures
        # A small head: first a portrait, made from the head and shoulders only
        name = "figur.png"
        k.pictures[name] = png(1080, 1920, k.jobs[0])
        k.found = png(1080, 1920, spot=(340, 190, 200, 260))
        k.gallery(name)
        page.click("#toSeries")
        k.wait_text("#seriesInfo", "Augen würden unscharf")
        assert k.jobs[-1]["words"]["inputs"]["text"] == "head:20"
        page.click("#seriesPortrait")
        k.wait_text("#notes", "nur der Ausschnitt")
        assert k.text("#go") == "4 Bilder erstellen" and page.evaluate("document.querySelector('#preview').decode().then(() => [document.querySelector('#preview').naturalWidth, document.querySelector('#preview').naturalHeight])") == [1024, 1024]
        crop = page.evaluate("crops.get(document.querySelector('#photo').files[0])")
        assert crop["width"] == crop["height"] == 546 and crop["x"] <= 340 and crop["x"] + 546 >= 540 and crop["y"] <= 190 and crop["y"] + 546 >= 450, crop
        portrait = k.create(jobs=4)[0]
        assert portrait["photo"]["_meta"] and struct.unpack(">II", k.uploads["eingabe.png"][16:24]) == (1024, 1024)
        assert page.is_hidden("#trainMade")

        # A large one, like on that portrait: two ways with two sizes, and the build has to be chosen
        last = list(k.pictures)[-1]
        k.found = png(1024, 1024, spot=(300, 100, 400, 500))
        k.gallery(last)
        page.click("#toSeries")
        k.wait_text("#seriesInfo", "groß genug")
        assert page.evaluate("[...document.querySelector('#seriesWay').options].map(x => x.value)") == ["probe", "all", "krea-probe", "krea-all"]
        page.click("#seriesGo")
        assert page.is_visible("#series"), "without a build"
        page.click("#seriesClose")
        page.click("#close")
        # A run like those from before 0.80
        k.clear()
        page.select_option("#model", SDXL)
        k.found = png(1080, 1920, spot=(340, 190, 200, 260))
        k.gallery(name)
        scenes = [f"{view}, scene {i}" for view in ("close-up portrait", "upper body", "full body from head to feet") for i in range(8)]
        page.evaluate("lines => fillSeries(ALONE + ' New picture: {Szene}.', lines, '1', null, 2)", "\n".join(scenes))
        assert page.evaluate("crops.get(document.querySelector('#photo').files[0])") is None
        assert k.value("#scenes").split("\n") == scenes and k.value("#like") == "2" and k.text("#go") == "24 Bilder erstellen"
        page.evaluate("() => { const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }")
        made = k.create(jobs=24)
        for g, scene in zip(made, scenes):
            assert g["photo"]["_meta"] and g["save"]["_meta"]["title"] == scene and scene in json.dumps(g["prompt"])
            assert ("The camera is far away" in json.dumps(g["prompt"])) == scene.startswith("full body") and ("further away" in json.dumps(g["prompt"])) == scene.startswith("upper body"), g["prompt"]
            assert g["latent"]["inputs"]["width"] == g["latent"]["inputs"]["height"], g["latent"]
        page.click("#trainMade")
        page.wait_for_selector("#trainer[open]")
        captions = "[...document.querySelectorAll('#trainRows textarea')].map(x => x.value)"
        assert page.evaluate(captions) == scenes
        # Every head is looked at: this one has room above it
        page.wait_for_function("document.querySelectorAll('#trainRows [data-head=ok]').length === 24")
        assert k.text("#trainHeads") == "" and "away" not in " ".join(scenes)
        page.click("#trainRows .picked button >> nth=1")
        assert k.text("#trainSave") == "23 Bilder speichern"
        page.click("#trainRows img >> nth=0")
        page.wait_for_selector("#zoom[open]")
        page.keyboard.press("ArrowRight")
        assert page.evaluate("document.querySelector('#zoomed').src === document.querySelectorAll('#trainRows img')[1].src")
        page.click("#zoomClose")
        page.fill("#trainName", "Figur")
        page.fill("#trainWord", "kinolook7 man")
        page.click("#trainSave")
        k.wait_text("#trainInfo", "23 Bilder mit Beschreibung gespeichert")
        sent = k.posts[-1][1]["pictures"]
        assert len(sent) == 23 and sent[0]["text"] == "kinolook7 man, " + scenes[0] and sent[1]["text"].endswith(scenes[2])
        page.click("#trainClose")
        k.open()  # the captions are in the pictures, not only in the page
        k.gallery()
        last = list(k.pictures)[-1]
        page.hover(f'#thumbs > div[data-name="{last}"]')
        page.check(f'#thumbs > div[data-name="{last}"] [type=checkbox]')
        page.click("#trainSelected")
        page.wait_for_selector("#trainer[open]")
        assert page.evaluate(captions) == scenes[-1:]
        page.wait_for_selector("#trainRows [data-head=ok]")  # a late result would count for the next check
        page.click("#trainClose")

        # A head at the edge or none at all: said at the picture, and asked before saving
        page.evaluate("() => { window.asked = []; window.confirm = x => { asked.push(x); return false; }; }")
        border = lambda: page.eval_on_selector("#trainRows > div", "x => getComputedStyle(x).borderTopWidth")
        for spot, state, text in (((340, 40, 200, 260), "tight", "Wenig Platz über dem Kopf"), ((340, 0, 200, 260), "edge", "klebt am Rand"), ((0, 0, 0, 0), "none", "Kein Kopf")):
            page.evaluate("headFound.clear()")
            k.found = png(1080, 1920, spot=spot)
            page.click("#trainSelected")
            page.wait_for_selector(f"#trainRows [data-head={state}]")
            assert text in k.text("#trainRows"), state
            page.fill("#trainName", "Figur")
            if state == "edge":
                assert "Auf 1 Bild fehlt der Kopf" in k.text("#trainHeads") and border() == "3px"
                posts = len(k.posts)
                page.click("#trainSave")
                asked = page.evaluate("asked")
                assert len(asked) == 1 and "Trotzdem speichern?" in asked[0] and len(k.posts) == posts and "Speichere" not in k.text("#trainInfo")
                page.click("#trainRows .picked button")
            assert border() == "0px" and k.text("#trainHeads") == "", "left out, a thing without a head, or only little space"
            page.click("#trainClose")


def test_tasten():
    """Keys for the buttons of the open picture and of the ticked ones; never while writing."""
    with maindory() as k:
        page, press, asked = k.page, k.page.keyboard.press, []
        page.on("dialog", lambda d: asked.append(d.message))
        for text in ("Eins", "Zwei", "Drei", "Vier"):
            k.create(text)
        one, two, three, four = k.pictures

        def shown():
            return page.evaluate("document.querySelector('#viewer').open ? pictures[current] : null")

        def shows(name):
            page.wait_for_function("name => (document.querySelector('#viewer').open ? pictures[current] : null) === name", arg=name)

        def bin_is(*names):
            page.wait_for_function("names => Object.keys(trash.all).sort().join() === names", arg=",".join(sorted(names)))
            assert sorted(k.stored.get("/userdata/picture-trash.json", {})) == sorted(names)
        k.gallery(three)
        page.wait_for_selector("#reuseBox", state="visible")
        assert page.get_attribute("#star", "title") == "Taste F" and page.get_attribute("#toJpg", "title").endswith("Taste J")
        press("f")
        page.wait_for_selector("#star[aria-pressed=true]")
        press("Shift+F")
        press("Control+f")
        page.wait_for_timeout(100)
        assert page.get_attribute("#star", "aria-pressed") == "true"
        # Writing stays writing
        page.fill("#comment", "")
        page.focus("#comment")
        page.keyboard.type("fsjt")
        press("Delete")
        press("Control+z")
        assert shown() == three and page.is_hidden("#painter") and page.get_attribute("#star", "aria-pressed") == "true"
        page.fill("#comment", "")
        page.focus("#close")
        press("o")
        assert page.evaluate("document.activeElement.id") == "moveShown"
        press("Escape")
        page.evaluate("document.activeElement.blur()")
        assert shown() == three
        press("a")
        page.wait_for_selector("#painter[open]")
        press("j")  # belongs to the window on top
        page.click("#paintClose")
        page.click(f"#thumbs > div[data-name='{three}'] .open")
        shows(three)
        # Away without a question, on to the older one, at the end back to a newer one
        press("Delete")
        bin_is(three)
        shows(two)
        press("Delete")
        bin_is(three, two)
        shows(one)
        press("Delete")
        bin_is(three, two, one)
        shows(four)
        assert not asked and not k.deleted
        press("Control+z")
        bin_is(three, two)
        shows(one)
        assert "1 Bild zurückgeholt" in k.text("#viewerInfo")
        press("Shift+Delete")
        shows(four)
        assert len(asked) == 1 and k.deleted == [one]
        press("Control+z")
        bin_is(three)
        shows(two)
        press("Escape")
        page.wait_for_function("!document.querySelector('#viewer').open")
        # The ticked ones
        press("Delete")
        press("s")
        page.wait_for_timeout(100)
        assert len(asked) == 1 and page.locator("dialog[open]").count() == 0, "nothing ticked"
        page.check(f"#thumbs > div[data-name='{four}'] input")
        press("Control+a")
        assert k.text("#selected") == "2 ausgewählt"
        press("v")
        page.wait_for_selector("#duo[open]")
        press("Escape")
        page.wait_for_selector("#duo", state="hidden")
        assert k.text("#selected") == "2 ausgewählt", "only the window on top"
        page.focus("#byText")
        press("Delete")
        press("Control+a")
        page.evaluate("document.activeElement.blur()")
        press("Escape")
        assert page.is_hidden("#selection")
        page.check(f"#thumbs > div[data-name='{four}'] input")
        press("Control+a")
        press("Delete")
        bin_is(four, three, two)
        press("Control+z")
        bin_is(three)
        assert k.text("#importInfo") == "2 Bilder zurückgeholt." and len(asked) == 1
        # In the bin Del really deletes
        page.click("#folders button:has-text('Papierkorb')")
        page.click(f"#thumbs > div[data-name='{three}'] .open")
        shows(three)
        assert k.text("#trashShown") == "Wiederherstellen"
        press("Delete")
        page.wait_for_function("!document.querySelector('#viewer').open")
        bin_is()
        assert len(asked) == 2 and k.deleted == [one, three]


def test_ganzer_koerper():
    """Training pictures from two pictures of one figure: the face from one, the body from the other."""
    with maindory() as k:
        page = k.page
        k.create("Ein Mann, Porträt")
        k.create("Derselbe Mann am Strand")
        face, whole = k.pictures
        k.pictures["foto.png"] = png()
        k.found = png(1024, 1024, spot=(300, 100, 400, 500))
        k.gallery(face)
        page.click("#toSeries")
        k.wait_text("#seriesInfo", "groß genug")
        page.click("#bodyPick")
        assert page.locator("#pickerList button").count() == 2, "without the open picture"
        page.keyboard.press("Delete")
        page.keyboard.press("ArrowRight")
        page.click("#pickerList [aria-label='foto.png']")
        k.wait_text("#pickerInfo", "echte Person")
        assert page.is_visible("#picker") and page.is_hidden("#bodyShown")
        page.click(f"#pickerList [aria-label='{whole}']")
        page.wait_for_selector("#bodyShown", state="visible")
        page.click("#bodyClear")
        assert page.is_hidden("#bodyShown")
        page.click("#seriesClose")
        # A run like those from before 0.80, which can still be loaded
        lines = ["full body from head to feet, seen from the front, standing straight, wearing a fitted gray T-shirt and slim black trousers"]
        page.evaluate("async ([line, whole]) => fillSeries(`${FACE_AND_BODY}${ALONE} The person is an adult man. New picture: {Szene}.`, line, '1', null, 3, await fileList(whole))", [lines[0], whole])
        k.wait_text("#secondInfo", "derselben Figur")
        assert page.evaluate("['photo', 'second'].map(x => document.getElementById(x).files[0].name)") == [face, whole]
        for model in (KREA, FLUX, KLEIN, QWEN):
            page.select_option("#model", model)
            g, = k.create()
            text = g["prompt"]["inputs"].get("text", g["prompt"]["inputs"].get("prompt"))
            assert g["photo"]["_meta"] and g["photo2"]["_meta"] and "same single person" in text and "together in one" not in text, (model, text)
        # Older runs also have close views. They come from the body picture alone, also when one is made again, here and after loading the run
        lines.append("close view of only the legs, from the thighs to the feet, seen from behind")
        page.evaluate("() => { const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }")
        page.fill("#scenes", lines[-1] + "\n" + lines[0])
        words = lambda g: g["prompt"]["inputs"].get("text", g["prompt"]["inputs"].get("prompt"))

        def right(close, full, note):
            assert "photo2" not in close and close["photo"]["_meta"]["source"] == whole and close["save"]["_meta"]["title"] == lines[-1], (note, close)
            assert lines[-1] in words(close) and "adult man" in words(close) and "image 1" not in words(close) and "face" not in words(close), (note, words(close))
            assert full["photo"]["_meta"]["source"] == face and full["photo2"]["_meta"]["source"] == whole and "same single person" in words(full), (note, full)
        for model in (FLUX, KLEIN, QWEN, KREA):
            page.select_option("#model", model)
            close, full = k.create(jobs=2)
            right(close, full, model)
        assert close["edit"]["inputs"]["ref_position"].startswith("beside") and close["edit"]["inputs"]["ref_boost"] == 2 and k.value("#like") == "3", close["edit"]
        page.click("#variants button >> nth=0")
        again, = k.create(button="#again")
        right(again, full, "again")
        # Every scene with its own seed is ticked for training pictures; without it all start from the same one
        seeds = lambda made: [g["sample"]["inputs"]["seed"] for g in made]
        assert page.is_checked("#ownSeeds")
        page.fill("#count", "2")
        assert len(set(seeds(k.create(jobs=4)))) == 4 and k.left[-4:] == [4, 3, 2, 1], "the helper shows how many are left"
        page.uncheck("#ownSeeds")
        a, b, c, d = seeds(k.create(jobs=4))
        assert (a, b) == (c, d) and a != b
        page.fill("#count", "1")
        # Portraits need no body: with it the camera moved back and the figure was sometimes there twice. A stored one with both loses it when it is made again
        portrait = "close-up portrait, laughing"
        page.fill("#scenes", portrait + "\n" + lines[0])
        for model in (FLUX, KLEIN, QWEN, KREA):
            page.select_option("#model", model)
            close, both = k.create(jobs=2)
            assert both["photo2"] and "same single person" in words(both), (model, both)
            assert "photo2" not in str(close) and "source2" not in str(close) and close["photo"]["_meta"]["source"] == face and "image 1" not in words(close) and portrait in words(close), (model, close)
            old = page.evaluate("([g, line, portrait]) => { const words = g.prompt.inputs, field = 'text' in words ? 'text' : 'prompt'; words[field] = words[field].replace(line, portrait).replace(ROOM['full body'], ''); faceOnly(g); return g; }", [both, lines[0], portrait])
            for x in (old, close):
                del x["save"], x["sample"]["inputs"]["seed"]
            assert old == close, (model, old, close)
        page.fill("#scenes", "\n".join([lines[-1], lines[0], portrait]))
        k.create(jobs=3)
        k.open()
        page.evaluate("() => { const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }")
        k.gallery()
        page.wait_for_function("document.querySelector('#byRun').options.length > 2")
        page.select_option("#byRun", index=2)
        page.click("#runOpen")
        k.wait_text("#notes", "Trainingslauf mit")
        assert page.evaluate("['photo', 'second'].map(x => document.getElementById(x).files[0].name)") == [face, whole] and "same single person" in k.value("#scene") and set(k.value("#scenes").split("\n")) == {lines[0], lines[-1], portrait}
        page.click(f'#variants button[title="{portrait}"]')
        again, = k.create(button="#again")
        assert "photo2" not in again and again["photo"]["_meta"]["source"] == face and "image 1" not in words(again), again
        page.click(f'#variants button[title="{lines[-1]}"]')
        again, = k.create(button="#again")
        right(again, full, "loaded")
        page.select_option("#byRun", "")
        # The next figure starts without the old body
        k.gallery(face)
        page.click("#toSeries")
        page.wait_for_selector("#series[open]")  # the text below is still the old one until then
        k.wait_text("#seriesInfo", "groß genug")
        assert page.is_hidden("#bodyShown")


def test_einevorlage():
    """The new way for training pictures: portraits are made from the face, all others by FLUX 3 from the face and the body picture with the figure in its middle, by other models from the body picture alone. FLUX 3 and the LoRA for the skin are chosen by itself."""
    skin = "Flux3 image klein Natural facial skin texture_000005000.safetensors"
    with maindory(missing=(FLUX,)) as k:
        page = k.page
        k.create("Ein Mann, Porträt")
        k.gallery(*k.pictures)
        page.click("#toSeries")
        page.wait_for_selector("#seriesMissing", state="visible")
        assert page.is_visible("#missingModel") and page.is_visible("#missingSkin")
        assert "huggingface.co/black-forest-labs/" in page.get_attribute("#missingModel a", "href") and "/3044776/" in page.get_attribute("#missingSkin a", "href")
        k.wait_text("#seriesInfo", "Gesicht")
        page.select_option("#figure", "man")
        page.select_option("#body", "a slim build")
        page.click("#seriesGo")
        assert page.is_visible("#series") and k.value("#scene") != "" and "same adult person" not in k.value("#scene"), "nothing starts without the files"
        page.select_option("#seriesWay", "krea-probe")
        assert page.is_hidden("#seriesMissing"), "Krea 2 needs none of them"
        page.evaluate("[...document.querySelector('#model').options].filter(x => MODELS[x.value] === 'krea2').forEach(x => x.remove())")
        page.select_option("#seriesWay", "krea-all")
        assert page.is_visible("#missingKrea") and page.is_hidden("#missingModel") and page.is_hidden("#missingSkin")
    LORAS[skin] = "flux3"
    OPTIONS["LoraLoaderModelOnly"][1].append(skin)
    try:
        one_original(skin)
    finally:
        del LORAS[skin]
        OPTIONS["LoraLoaderModelOnly"][1].remove(skin)


def one_original(skin):
    with maindory() as k:
        page = k.page
        k.create("Ein Mann, Porträt")
        k.create("Derselbe Mann, ganze Figur")
        face, whole = k.pictures
        k.pictures[whole] = png(832, 1248, k.jobs[-1])
        k.found = png(1024, 1024, spot=(300, 100, 400, 500))
        k.gallery(face)
        page.click("#toSeries")
        k.wait_text("#seriesInfo", "groß genug")
        assert k.value("#seriesWay") == "probe" and k.text("#setsInfo") == "Zusammen: 4 Bilder" and page.is_visible("#body") and page.is_visible("#figure") and page.is_hidden("#seriesMissing")
        page.select_option("#figure", "man")
        page.select_option("#body", "a slim build")
        page.click("#seriesGo")
        k.wait_text("#seriesInfo", "ganzen Körper aus")
        page.click("#bodyPick")
        page.click(f"#pickerList [aria-label='{whole}']")
        page.wait_for_selector("#bodyShown", state="visible")
        assert k.value("#body") == "a slim build", "the picture does not replace the words"
        # The figure stands at the right edge, as on a real picture
        k.found = png(832, 1248, spot=(466, 50, 332, 1160))
        page.click("#seriesGo")
        k.wait_text("#notes", "alle 26 Bilder")
        assert k.jobs[-1]["words"]["inputs"]["text"] == "person:20"
        k.wait_text("#secondInfo", "derselben Figur")
        assert page.evaluate("['photo', 'second'].map(x => document.getElementById(x).files[0].name)") == [face, whole]
        middle = page.evaluate("crops.get(document.querySelector('#second').files[0])")
        upper = {"x": 432, "y": 0, "width": 400, "height": 723}
        assert middle == {"x": 432, "y": 0, "width": 400, "height": 1248, "upper": upper}, middle
        assert k.value("#like") == "2.5" and k.value("#format") == "1:1" and page.is_checked("#ownSeeds") and k.text("#go") == "4 Bilder erstellen"
        assert k.value("#model") == FLUX and page.evaluate("chosenLoras()") == [{"name": skin, "strength": 1}] and [k.value("#" + x) for x in ("steps", "sampler", "scheduler", "size")] == ["16", "euler", "simple", "1"]
        lines = k.value("#scenes").split("\n")
        words = lambda g: g["prompt"]["inputs"].get("text", g["prompt"]["inputs"].get("prompt"))
        page.evaluate("() => { const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }")

        def right(made, model, note=""):
            for g, line in zip(made, lines):
                portrait, waist, note = line.startswith("close-up portrait"), line.startswith("upper body"), (model, note)
                both, part = model == FLUX and not portrait, None if portrait else {**upper, "whole": middle} if waist else middle
                assert ("photo2" in g) == ("source2" in g) == both and g["save"]["_meta"]["title"] == line and line in words(g) and "adult man" in words(g), (note, g)
                assert [words(g).count(x) for x in ("<ref_image_0>", "<ref_image_1>", "in the reference image")] == ([3, 3, 0] if both else [0, 0, 2 if portrait else 3]), (note, words(g))
                if both:
                    assert g["photo"]["_meta"]["source"] == face and "crop" not in g["photo"]["_meta"] and g["sample"]["inputs"]["positive"] == ["edit2", 0] and g["edit2"]["inputs"]["conditioning"] == ["edit", 0], (note, g)
                body = g["photo2" if both else "photo"]["_meta"]
                assert body["source"] == (face if portrait else whole) and body.get("crop") == part, (note, body)
                assert not any(x in words(g).lower() for x in ("image 1", "image 2", "camera is far away", "{szene}", "realistic")), (note, words(g))
                assert "has a slim build" in words(g) and "empty background above" in words(g) and ("same width and thickness" in words(g)) == (not portrait) and "empty background" not in line, (note, words(g))
        for model in (FLUX, KLEIN, KREA):
            page.select_option("#model", model)
            made = k.create(jobs=4)
            right(made, model)
            if model == FLUX:
                assert all(model_chain(g) == [skin] for g in made)
        assert [(g["edit"]["inputs"]["ref_boost"], g["edit"]["inputs"]["ref_position"]) for g in made] == [(3, "aligned (trained)")] + [(2.5, "aligned (trained)")] * 3
        width, height = struct.unpack(">II", k.uploads["eingabe.png"][16:24])
        assert height > 2.5 * width, "only the part around the figure is sent"
        # Again after loading the run: both originals come back, with the same part
        everything = list(lines)
        for model in (FLUX, KREA):
            lines[:] = everything
            loaded(k, model, face, whole, middle, lines, right)
        # All of them, for a woman, and without a figure that was found
        k.found = png(1024, 1024, spot=(300, 100, 400, 500))
        k.gallery(face)
        page.click("#toSeries")
        page.wait_for_selector("#series[open]")
        k.wait_text("#seriesInfo", "groß genug")
        page.select_option("#seriesWay", "all")
        page.select_option("#figure", "woman")
        page.select_option("#body", "a slim build")
        page.click("#bodyPick")
        page.click(f"#pickerList [aria-label='{whole}']")
        page.wait_for_selector("#bodyShown", state="visible")
        k.found = png(832, 1248)
        page.click("#seriesGo")
        k.wait_text("#notes", "konnte nicht nachsehen")
        lines = k.value("#scenes").split("\n")
        count = lambda x: sum(line.startswith(x) for line in lines)
        assert len(set(lines)) == 26 and (count("close-up portrait"), count("upper body"), count("full body")) == (8, 8, 10) and sum("from behind" in x for x in lines) == 2
        assert sum("swimsuit" in x for x in lines) == 9 and not any(x in k.value("#scenes") for x in ("[", "undefined", "no shirt", "bare upper", "briefs"))
        assert all("barefoot" in x or "shoes" in x or "sneakers" in x or "boots" in x for x in lines if x.startswith("full body shot")), "unnamed shoes are copied"
        assert page.evaluate("crops.get(document.querySelector('#second').files[0])") is None and "adult woman" in k.value("#scene")
        three_originals(k, face, whole, middle)


def three_originals(k, face, whole, middle):
    """The same with Krea 2: every new picture has exactly one of three originals, with the values the maker of the edit LoRA names."""
    page = k.page
    k.clear()  # the 26 scenes are still in the form
    k.create("Derselbe Mann, Oberkörper")
    chest = list(k.pictures)[-1]
    k.pictures[chest] = png(1024, 1024, k.jobs[-1])

    def window():
        k.found = png(1024, 1024, spot=(300, 100, 400, 500))
        k.gallery(face)
        page.click("#toSeries")
        page.wait_for_selector("#series[open]")
        k.wait_text("#seriesInfo", "groß genug")
        assert page.is_hidden("#waistBox"), "only for Krea 2"
        page.select_option("#seriesWay", "krea-all")
        assert k.text("#setsInfo") == "Zusammen: 26 Bilder" and "3 Bilder der Figur" in k.text("#seriesWayInfo") and page.is_visible("#waistBox") and page.is_hidden("#waistShown")
        page.select_option("#seriesWay", "krea-probe")
        assert k.text("#setsInfo") == "Zusammen: 4 Bilder" and page.is_hidden("#seriesMissing")
        page.select_option("#figure", "man")
        page.select_option("#body", "a slim build")
        page.click("#bodyPick")
        page.click(f"#pickerList [aria-label='{whole}']")
        page.wait_for_selector("#bodyShown", state="visible")
    window()
    page.click("#seriesGo")
    k.wait_text("#seriesInfo", "Bild vom Oberkörper aus")
    page.click("#waistPick")
    page.click(f"#pickerList [aria-label='{chest}']")
    page.wait_for_selector("#waistShown", state="visible")
    k.found = png(832, 1248, spot=(466, 50, 332, 1160))
    page.evaluate("document.querySelector('#mode').value = 'rebalance'")
    page.click("#seriesGo")
    k.wait_text("#notes", "Krea 2 Best Practice: alle 26 Bilder")
    k.wait_text("#secondInfo", "dritten Bild")
    assert k.value("#model") == KREA and page.evaluate("chosenLoras()") == [] and [k.value("#" + x) for x in ("like", "size", "format", "mode")] == ["2", "2", "1:1", "normal"] and k.text("#go") == "4 Bilder erstellen"
    part = page.evaluate("crops.get(waists.get(document.querySelector('#second').files[0]))")
    assert part["waist"] and "upper" not in part, part
    assert page.evaluate("VISIBLE_KREA.flatMap((x, i) => x === VISIBLE[i] ? [] : [i])") == [3, 11, 13, 21, 25] and page.evaluate("PROBE.every(x => VISIBLE_KREA.includes(x))"), "every one of the new words is found in its text"
    lines = k.value("#scenes").split("\n")
    words = lambda g: g["prompt"]["inputs"].get("prompt", g["prompt"]["inputs"].get("text"))

    def right(made, note=""):
        for g, line in zip(made, lines):
            portrait, waist, edit = line.startswith("close-up portrait"), line.startswith("upper body"), g["edit"]["inputs"]
            assert g["save"]["_meta"]["title"] == line and line in words(g) and "adult man" in words(g) and "has a slim build" in words(g), (note, g)
            assert (edit["ref_boost"], edit["ref_position"], g["prompt"]["inputs"]["grounding_px"]) == (2, "aligned (trained)", 768) and "source_latent_b" not in edit and "image_b" not in g["prompt"]["inputs"] and "balanced" not in g, (note, g)
            assert (g["latent"]["inputs"]["width"], g["latent"]["inputs"]["height"]) == (1456, 1456), (note, g["latent"])
            assert edit["source_image"] == g["source"]["inputs"]["pixels"] == g["prompt"]["inputs"]["image"] == ["photo", 0] and "photo2" not in g, (note, g)
            assert g["photo"]["_meta"]["source"] == (face if portrait else chest if waist else whole) and g["photo"]["_meta"].get("crop") == (None if portrait else part if waist else middle), (note, g["photo"])
            assert "ref_image" not in words(g) and "same adult person as in the reference image." in words(g) and ("same width and thickness" in words(g)) == (not portrait), (note, words(g))
    right(k.create(jobs=4))
    scene, everything = k.value("#scene"), list(lines)
    # Again after loading the run: all three come back, for new pictures as well
    k.open()
    page.evaluate("() => { const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }")
    k.gallery()
    page.wait_for_function("document.querySelector('#byRun').options.length > 4")
    run = page.evaluate("async name => runOf(await storedGraph(await (await fetch(pictureUrl(name))).blob()))", list(k.pictures)[-1])
    page.select_option("#byRun", run)
    page.click("#runOpen")
    k.wait_text("#notes", "Trainingslauf mit 4")
    assert k.value("#scene") == scene and k.value("#model") == KREA and [k.value("#like"), k.value("#size")] == ["2", "2"]
    assert page.evaluate("['photo', 'second'].map(x => document.getElementById(x).files[0].name).concat(waists.get(document.querySelector('#second').files[0]).name)") == [face, whole, chest]
    for line in everything:
        page.click(f'#variants button[title="{line}"]')
        lines[:] = [line]
        right(k.create(button="#again"), "loaded")
    lines[:] = k.value("#scenes").split("\n")
    right(k.create(jobs=4), "new")


def loaded(k, model, face, whole, middle, lines, right):
    page = k.page
    k.open()
    page.evaluate("() => { const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }")
    k.gallery()
    page.wait_for_function("document.querySelector('#byRun').options.length > 4")
    page.select_option("#byRun", page.evaluate("name => [...document.querySelector('#byRun').options].find(x => x.text.endsWith(name)).value", model.removesuffix(".safetensors")))
    page.click("#runOpen")
    k.wait_text("#notes", "Trainingslauf mit 4")
    assert page.evaluate("['photo', 'second'].map(x => document.getElementById(x).files[0].name)") == [face, whole] and k.value("#model") == model
    assert "{Szene}" in k.value("#scene") and "empty background" not in k.value("#scene") and "Shoulders" not in k.value("#scene") and ("<ref_image_1>" in k.value("#scene")) == (model == FLUX), k.value("#scene")
    assert model == FLUX or k.value("#like") == "2.5"
    assert page.evaluate("crops.get(document.querySelector('#second').files[0])") == middle, "the whole figure, not only the upper body"
    for line in list(lines):
        page.click(f'#variants button[title="{line}"]')
        lines[:] = [line]
        right(made := k.create(button="#again"), model, "loaded")
    if model == FLUX: # a line changed to a portrait: only the face is left
        g = page.evaluate("g => (faceOnly(g), g)", made[0])
        assert "photo2" not in str(g) and "edit2" not in str(g) and "ref_image" not in str(g) and "same adult person as in the reference image." in g["prompt"]["inputs"]["text"], g
    page.select_option("#byRun", "")


def test_schmaler_explorer():
    """In a narrow window the explorer shows one column, the names on top lead to the other one."""
    with maindory(width=390) as k:
        page = k.page
        k.create("Ein Baum")
        k.gallery()
        page.evaluate("$('explorerOpen').click()")
        page.wait_for_selector("#explorer .paneList > div")
        left, right = page.locator(".pane").nth(0), page.locator(".pane").nth(1)
        assert left.locator(".paneList").is_visible() and not right.locator(".paneList").is_visible()
        assert left.locator(".paneList").bounding_box()["height"] > 100
        assert page.evaluate("$('explorer').scrollWidth <= $('explorer').clientWidth")
        right.locator(".side").click()
        assert right.locator(".paneList").is_visible() and not left.locator(".paneList").is_visible() and right.locator(".side").get_attribute("aria-pressed") == "true"
        page.set_viewport_size({"width": 1500, "height": 900})
        assert left.locator(".paneList").is_visible() and right.locator(".paneList").is_visible() and not left.locator(".side").is_visible()


def test_anzahl():
    """The number of pictures: minus, plus or typed, from 1 to 10."""
    with maindory() as k:
        page = k.page
        page.dispatch_event("#countLess", "click")
        assert k.value("#count") == "1" and page.get_attribute("#countLess", "aria-disabled") == "true"
        for _ in range(11):
            page.dispatch_event("#countMore", "click")
        assert k.value("#count") == "10" and k.text("#go").startswith("10 Bilder") and page.get_attribute("#countMore", "aria-disabled") == "true"
        for typed, kept in (("25", "10"), ("0", "1"), ("", "1"), ("5", "5")):
            page.fill("#count", typed)
            page.locator("#count").blur()
            assert k.value("#count") == kept, typed
        page.fill("#scene", "Ein Baum")
        k.create(jobs=5)


def test_hinweise():
    """The shape and number come first, the settings of the model stand together, the LoRAs last. The "i" explains samplers and schedulers for the chosen model."""
    with maindory() as k:
        page = k.page
        order = ["format", "size", "count", "model", "exact", "keep", "mode", "loraFold", "pairFold", "actions"]
        assert page.evaluate("ids => [...document.querySelectorAll(ids.map(x => '#' + x).join())].map(x => x.id)", order) == order
        page.keyboard.press("Alt+Digit3")
        assert page.evaluate("document.activeElement.id") == "format"
        page.keyboard.press("Alt+Digit4")
        assert page.evaluate("document.activeElement.parentElement.id") == "loraFold"
        page.evaluate("""() => {
          document.querySelector("#exact").open = true;
          for (const [id, names] of [["sampler", ["res_multistep_cfg_pp"]], ["scheduler", ["simple", "karras"]]])
            for (const name of names) if (!has(id, name)) $(id).add(new Option(name));
        }""")
        def rows(which):
            page.click(f"#{which}Hint")
            page.wait_for_selector("#hints:popover-open")
            text = page.inner_text("#hints")
            page.click("#hints button")
            page.wait_for_selector("#hints", state="hidden")
            return text
        good, bad = rows("sampler").split("Besser nicht")
        assert "Krea 2" in good and good.index("euler") < good.index("er_sde") and "Vorgabe. Schnell" in good and "alle mit cfg_pp" in bad and "bringt nichts" in bad
        assert "karras" in rows("scheduler").split("Besser nicht")[1]
        page.select_option("#mode", "rebalance")
        text = rows("sampler")
        assert "mit Rebalance" in text and text.index("er_sde") < text.index("euler")
        # Every family has its table, and its default stands in the first row, once
        assert page.evaluate("""() => Object.keys(FAMILIES).filter(f => GOOD_SAMPLERS[f]?.[0][0] !== FAMILIES[f].sampler
          || schedulerHints(f)[0][1][0][0] !== (FAMILIES[f].scheduler ?? "simple"))""") == []


def test_warteliste():
    """Orders survive a reload and a new start, with their photos, and only once; encrypted if the pictures are."""
    with maindory() as k:
        page = k.page
        label = lambda: k.text("#waiting") if page.is_visible("#waiting") else ""
        kept = lambda: page.evaluate("keepQueue.then(() => inDb(all => all.getAll())).then(all => all.map(x => [x.iv !== null, new TextDecoder().decode(x.data)]))")
        k.create("Eine Frau")
        k.gallery(next(iter(k.pictures)))
        page.click("#editWhole")
        take(k, False)
        k.running = True
        before = len(k.jobs)
        page.fill("#scene", "Am Strand")
        page.fill("#count", "3")
        page.evaluate("document.querySelector('#keep').checked = true, document.querySelector('#seed').value = '18446744073709551615'")
        page.click("#go")
        page.wait_for_function("running?.saved.job")
        k.clear()
        page.fill("#scene", "Ein Baum")
        page.click("#go")
        page.wait_for_selector("#waiting li")
        assert page.is_hidden("#resume") and len(k.jobs) == before + 1
        assert [x[0] for x in kept()] == [False, False] and "Am Strand" in kept()[0][1] and "Ein Baum" in kept()[1][1]
        # The job that is being made is taken over, not sent again
        page.reload()
        k.ready()
        page.wait_for_function("running?.saved.job")
        k.wait_text("#waiting", "Ein Baum")
        assert "Am Strand" not in label() and len(k.jobs) == before + 1
        k.running = False
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        made = k.jobs[before:]
        assert [x["prompt"]["inputs"].get("text", x["prompt"]["inputs"].get("prompt")) for x in made] == ["Am Strand"] * 3 + ["Ein Baum"]
        assert [x["sample"]["inputs"]["seed"] for x in made[:3]] == [2 ** 64 - 1, 0, 1] and all(x["photo"]["_meta"] for x in made[:3])
        assert kept() == [] and page.locator("#variants button").count() == 4
        # Finished pictures of the order come back too
        page.evaluate("""() => { const real = create; let count = 0; create = async (...x) => { if (count++) { await new Promise(() => {}); } return real(...x); }; }""")
        page.fill("#scene", "Ein Haus")
        page.fill("#count", "2")
        page.click("#go")
        page.wait_for_function("running?.saved.done === 1")
        page.evaluate("keepQueue")
        page.reload()
        k.ready()
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig, 2 von 2')")
        assert page.locator("#variants button").count() == 2 and len(k.jobs) == before + 6
        # A new start waits for a click; the encrypted list shows nothing
        k.vault.update(on=True, ready=True)
        k.running = True
        page.fill("#scene", "Ein Geheimnis")
        page.fill("#count", "1")
        page.click("#go")
        page.wait_for_function("running?.saved.job")
        page.click("#go")
        page.wait_for_selector("#waiting li")
        assert [x[0] for x in kept()] == [True, True] and not any("Geheimnis" in x[1] for x in kept())
        other = page.context.new_page()  # a second window leaves them alone
        other.route("**/*", k.answer)
        other.route_web_socket("**/ws*", lambda ws: None)
        other.goto(page.url)
        other.wait_for_function("document.querySelectorAll('.lora').length")
        other.wait_for_timeout(500)
        assert other.evaluate("waiting.length") == 0 and other.is_hidden("#resume")
        other.evaluate("window.onbeforeunload = null")
        page.goto("about:blank")
        k.running = False
        other.goto(other.url)
        other.wait_for_selector("#resume", state="visible")
        assert other.locator("#waiting li").count() == 2 and "warten noch" in other.text_content("#status")
        before = len(k.jobs)
        other.locator("#waiting button").nth(1).click()
        other.click("#resume")
        other.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert len(k.jobs) == before, "the job was finished meanwhile"
        assert "erstellt" not in other.text_content("#caption"), "how long it took is not known after a reload"
        assert other.evaluate("keepQueue.then(() => inDb(all => all.getAll()))") == []
        # Without the key nothing readable is kept
        k.vault["ready"] = False
        k.running = True
        other.fill("#scene", "Ein Geheimnis")
        other.click("#go")
        other.wait_for_function("running?.saved.job")
        assert other.evaluate("keepQueue.then(() => inDb(all => all.getAll()))") == [] and other.evaluate("running.kept") is False
        k.running = False
        other.wait_for_function("!working")
        other.close()
        k.open()


def test_absturz():
    """If the program ends in the middle, the order goes back to the list and goes on after a click."""
    with maindory() as k:
        k.failure = "gone"
        k.page.fill("#scene", "Ein Baum")
        k.page.fill("#count", "2")
        k.page.click("#go")
        k.page.wait_for_selector("#resume", state="visible", timeout=20000)
        assert "2 Bilder, Ein Baum" in k.text("#waiting") and "Weitermachen" in k.text("#status")
        k.failure = None
        k.page.click("#resume")
        k.page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert len(k.jobs) == 2 and k.page.is_hidden("#waiting") and k.page.is_hidden("#resume")
        # Started again it is locked: the password is asked for, and no order gets lost
        k.failure, k.password = "gone", "geheim1"
        k.page.click("#go")
        k.page.wait_for_selector("#resume", state="visible", timeout=20000)
        k.failure, k.shut = None, True
        k.page.click("#resume")
        k.page.wait_for_selector("#reveal[open]")
        assert "2 Bilder, Ein Baum" in k.text("#waiting") and "gesperrt" in k.text("#status")
        k.page.fill("#revealPassword", "falsch")
        k.page.keyboard.press("Enter")
        k.wait_text("#revealInfo", "stimmt nicht")
        k.page.fill("#revealPassword", "geheim1")
        k.page.keyboard.press("Enter")
        k.page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert len(k.jobs) == 4 and k.page.is_hidden("#waiting") and k.page.is_hidden("#reveal")
        assert k.page.locator("#variants button").count() == 2
        # One that went wrong stays too, but does not hold up the next one
        k.page.fill("#count", "1")
        k.failure = "Etwas ging schief"
        k.create("Ein Haus")
        assert "Nicht fertig: Ein Haus" in k.text("#waiting") and k.page.is_visible("#resume")
        k.failure = None
        k.create("Ein See")
        assert k.text("#status").startswith("Fertig") and "Nicht fertig: Ein Haus" in k.text("#waiting")
        assert len(k.page.evaluate("keepQueue.then(() => inDb(all => all.getAll()))")) == 1
        k.page.click("#resume")
        k.page.wait_for_function("!working && !waiting.length")
        assert k.text("#status").startswith("Fertig") and k.page.evaluate("keepQueue.then(() => inDb(all => all.getAll()))") == []


def test_auslastung():
    """Red and then blinking: the memory of the computer and the temperature of the graphics card, nothing else."""
    with maindory() as k:
        for ram, heat, marked in ((90, 80, []), (91, 81, ["high", "high"]), (95, 84, ["high", "high"]), (96, 85, ["high alarm", "high alarm"])):
            k.load = {"cpu": 100, "cpu_temp": 99, "gpu": 100, "gpu_temp": heat, "ram": [ram, 100], "vram": [100, 100]}
            k.page.wait_for_function("heat => document.querySelector('#load').textContent.includes(heat + ' °C')", arg=heat)
            found = k.page.eval_on_selector_all("#load .high", "all => all.map(x => [x.className, x.textContent])")
            assert [x[0] for x in found] == marked and all(" °C" in x[1] or x[1].startswith("RAM") for x in found), found
            assert k.page.is_hidden("#load") and k.page.eval_on_selector_all("#machineWarn .high", "all => all.map(x => x.className)") == marked, "seen while folded"
        k.page.click("#machine summary")
        assert k.page.is_visible("#load") and k.page.is_hidden("#machineWarn")
        k.page.reload()
        k.ready()
        assert k.page.is_visible("#free"), "stays as it was left"


def test_boost():
    """Large programs are moved out while a picture is made, only with the tick, which is kept."""
    with maindory() as k:
        page, asked = k.page, lambda: [x[0] for x in k.posts].count("boost")
        page.click("#machine summary")
        page.wait_for_selector("#load:not([hidden])")
        assert page.is_hidden("#boostBox"), "not on Debian"
        k.load["boost"] = True
        page.wait_for_selector("#boost")
        k.create("Ein Baum")
        assert asked() == 0 and not page.is_checked("#boost")
        page.check("#boost")
        page.wait_for_function("pageSettings.all.boost")
        assert k.stored["/userdata/page-settings.json"] == {"boost": True}
        k.open()
        page.wait_for_selector("#boost")
        assert page.is_checked("#boost")
        k.boosts = [3 * 2**30]
        k.create("Ein Baum")
        k.wait_text("#boostInfo", "3,0 GB aus dem RAM")
        assert asked()
        k.create("Ein Haus")
        assert "3,0 GB" in k.text("#boostInfo"), "not needed: the last one stays"
    sys.path.insert(0, str(APP))
    import prozesse
    big, own = 150 * 2**20, prozesse.os.getpid()
    found = [(1, "chrome.exe", big, 0), (2, "chrome.exe", big, 0), (3, "klein.exe", big, 0), (4, "Code.exe", 3 * big, 0), (5, "Code.exe", 1, 0), (own, "python.exe", 9 * big, 0), (6, "python.exe", 1, 0)]
    assert prozesse.large(found, 5) == {1, 2, 6} and prozesse.large(found, 0) == {1, 2, 4, 5, 6}
    assert prozesse.boost(high=100) is None and prozesse.front() >= 0
    empty, prozesse.empty, prozesse.boosted = prozesse.empty, len, float("-inf")  # never the real programs of this PC
    try:
        assert prozesse.boost(high=0) is not None and prozesse.boost(high=0) is None, "not twice in a row"
    finally:
        prozesse.empty = empty


def test_speicher_vor_auftrag():
    """Emptied once before a new order if wanted, but not between its pictures nor for one made again."""
    with maindory() as k:
        page, freed = k.page, lambda: [x[0] for x in k.posts].count("/free")
        k.create("Ein Baum")
        assert freed() == 0 and not page.is_checked("#freeFirst")
        page.click("#settingsOpen")
        page.check("#freeFirst")
        k.wait_text("#freeFirstInfo", "Gespeichert")
        assert k.stored["/userdata/page-settings.json"] == {"freeFirst": True}
        k.open()
        assert page.is_checked("#freeFirst")
        page.fill("#count", "3")
        k.create("Ein Baum", jobs=3)
        assert freed() == 1
        page.click("#again")
        page.wait_for_function("!working && document.querySelectorAll('#variants button').length === 4")
        assert freed() == 1
        k.running = True  # another window is at work
        assert page.evaluate("freeMemory()") is False and freed() == 1
        k.running = False
        page.click("#settingsOpen")
        page.uncheck("#freeFirst")
        page.wait_for_function("!pageSettings.all.freeFirst")
        page.click("#settingsClose")
        page.fill("#count", "1")
        k.create("Ein Baum")
        assert freed() == 1


def test_werte_vergleichen():
    """One picture per value, everything else alike; the best one becomes the default of the model."""
    with maindory() as k:
        page = k.page
        page.evaluate("document.querySelector('#exact').open = true")
        page.select_option("#trial", "sampler")
        names = page.eval_on_selector_all("#trialNames input", "all => all.map(x => x.value)")
        assert names == ["euler", "er_sde", "res_multistep", "dpmpp_2m"] and "4 Bilder" in k.text("#go")
        page.uncheck("#trialNames input[value=dpmpp_2m]")
        made = k.create("Ein Baum", jobs=3)
        assert [x["sample"]["inputs"]["sampler_name"] for x in made] == names[:3] and len({x["sample"]["inputs"]["seed"] for x in made}) == 1
        page.locator("#variants button").nth(1).click()
        k.wait_text("#caption", "er_sde")
        page.click("#keepValue")
        k.wait_text("#keepValue", "Gemerkt")
        assert k.stored["/userdata/model-defaults.json"] == {KREA: {"sampler": "er_sde"}} and k.value("#sampler") == "er_sde"
        # The same value once more
        page.click("#again")
        page.wait_for_function("!working && document.querySelectorAll('#variants button').length === 4")
        assert k.jobs[-1]["sample"]["inputs"]["sampler_name"] == "er_sde"
        page.select_option("#trial", "steps")
        assert k.value("#trialList") == "8 12 16"
        page.fill("#trialList", "8")
        assert not page.evaluate("document.querySelector('#trialList').checkValidity()")
        page.fill("#trialList", "8 20")
        page.fill("#count", "2")
        assert [x["sample"]["inputs"]["steps"] for x in k.create("Ein Baum", jobs=4)] == [8, 20, 8, 20]
        assert "20 Schritte" in k.text("#caption")
        # Only one comparison at a time, and another model brings its own names
        page.check('.lora[data-name="stil.safetensors"] [type=checkbox]')
        page.select_option("#compare", "stil.safetensors")
        assert k.value("#trial") == "" and page.is_hidden("#trialSteps")
        page.select_option("#trial", "scheduler")
        assert k.value("#compare") == ""
        page.select_option("#model", CHROMA)
        assert page.eval_on_selector_all("#trialNames input", "all => all.map(x => x.value)") == ["beta", "simple"]
        k.clear()
        assert k.value("#trial") == "" and page.is_hidden("#trialNames") and "Bild erstellen" == k.text("#go")


def test_eigene_vorlagen():
    """Model, LoRAs, style, format and values under a name, with or without the prompt."""
    with maindory() as k:
        page = k.page
        page.evaluate("window.prompt = () => 'Porträt'")
        page.select_option("#mode", "rebalance")
        page.fill("#multiplier", "2")
        page.check('.lora[data-name="stil.safetensors"] [type=checkbox]')
        page.fill('.lora[data-name="stil.safetensors"] [type=number]', "0.7")
        page.select_option("#format", "3:4")
        page.select_option("#style", index=1)
        page.evaluate("document.querySelector('#exact').open = true")
        page.fill("#steps", "11")
        wanted, = k.create("Ein Mann")
        page.uncheck("#setupPrompt")
        page.click("#setupSave")
        k.wait_text("#setupInfo", "Gespeichert")
        assert list(k.stored["/userdata/setups.json"]) == ["Porträt"] and "Ein Mann" not in str(k.stored["/userdata/setups.json"])
        k.open()
        page.wait_for_function("document.querySelector('#setup').options.length === 2")
        page.select_option("#model", FLUX)
        page.fill("#scene", "Ein Mann")
        page.select_option("#setup", "Porträt")
        k.wait_text("#setupInfo", "Geladen")
        assert k.value("#scene") == "Ein Mann" and k.value("#model") == KREA
        g, = k.create()
        for x in (g, wanted):
            x["sample"]["inputs"].pop("seed")
            x["save"]["inputs"].pop("filename_prefix")
        assert g == wanted
        assert not page.is_checked("#setupPrompt")
        # With the prompt, its scenes and the start value
        page.fill("#scene", "Eine Frau")
        page.evaluate("for (const x of ['#scenesFold', '#randomFold', '#exact']) document.querySelector(x).open = true")
        page.fill("#scenes", "[9:16] im Wald\nam See")
        page.fill("#random", "Haare: blond, rot")
        page.check("#english")
        page.fill("#seed", "77")
        page.check("#setupPrompt")
        page.evaluate("window.prompt = () => 'Alles'")
        page.click("#setupSave")
        k.wait_text("#setupInfo", "Gespeichert")
        k.open()
        page.wait_for_function("document.querySelector('#setup').options.length === 3")
        page.fill("#scene", "Nicht gespeichert")
        page.evaluate("() => { window.confirm = () => false; }")
        page.select_option("#setup", "Alles")
        page.wait_for_function("document.querySelector('#setup').value === ''")
        assert k.value("#scene") == "Nicht gespeichert", "asked first"
        page.evaluate("() => { window.confirm = () => true; }")
        page.select_option("#setup", "Alles")
        k.wait_text("#setupInfo", "mit Prompt")
        assert [k.value(x) for x in ("#scene", "#scenes", "#random", "#seed", "#steps")] == ["Eine Frau", "[9:16] im Wald\nam See", "Haare: blond, rot", "77", "11"] and page.is_checked("#english") and page.is_checked("#keep") and page.is_checked("#setupPrompt")
        assert "2 Bilder" in k.text("#go")
        page.evaluate("() => { window.confirm = () => false; }")
        page.select_option("#setup", "Porträt")  # one without a prompt never asks
        k.wait_text("#setupInfo", "bleibt")
        assert k.value("#scene") == "Eine Frau"
        page.evaluate("() => { window.confirm = () => true; }")
        page.select_option("#setup", "Alles")
        page.click("#setupDelete")
        k.wait_text("#setupInfo", "Gelöscht")
        # Real photos keep their lock
        page.fill("#scenes", "")
        page.set_input_files("#photo", file("x.png", png()))
        page.wait_for_selector("#origin:not([hidden])")
        page.select_option("#setup", "")
        page.select_option("#setup", "Porträt")
        k.wait_text("#setupInfo", "gesperrt")
        assert not page.evaluate("chosenLoras().length || rebalanced()")
        page.click("#setupDelete")
        k.wait_text("#setupInfo", "Gelöscht")
        assert k.stored["/userdata/setups.json"] == {} and page.is_hidden("#setupDelete")


def test_preset_editor():
    """Presets keep the two figures and can be changed in a window without loading them."""
    with maindory() as k:
        page, saved = k.page, lambda: k.stored["/userdata/setups.json"]
        assert page.is_hidden("#setupOpen")
        page.click("#pairFold > summary")
        page.select_option("#pairOne", "stil.safetensors")
        page.select_option("#pairTwo", "zweite.safetensors")
        page.evaluate("chosenDoll = 0, moveDoll(() => ({ x: .4, d: .8 })), document.querySelector('#pairOneText').value = 'roter Mantel', window.prompt = () => 'Paar', window.confirm = () => true")
        page.fill("#pairOneStrength", "0.9")
        page.fill("#scene", "Am Strand")
        page.click("#setupSave")
        k.wait_text("#setupInfo", "Gespeichert")
        first = saved()["Paar"]
        assert [x["name"] for x in first["duo"]["figures"]] == ["stil.safetensors", "zweite.safetensors"] and first["duo"]["figures"][0]["strength"] == .9 and first["duo"]["places"][0]["x"] == .4
        # Saved without a change it stays the same
        page.click("#setupOpen")
        page.click("#setupForm .primary")
        k.wait_text("#setupEditInfo", "Gespeichert")
        assert saved() == {"Paar": first}, saved()
        # The likeness is in sight, but only for a model that knows it
        like = page.locator("#setupParts [type=range]")
        assert like.is_visible() and "Normal (2)" in page.inner_text("#setupParts")
        page.locator("#setupParts select.marked[aria-label=Modell]").select_option(FLUX)
        assert like.is_hidden()
        page.locator("#setupParts select.marked[aria-label=Modell]").select_option(KREA)
        like.fill("3")
        assert "Stark (3)" in page.inner_text("#setupParts")
        page.click("#setupForm .primary")
        page.wait_for_function("setups.all.Paar.strong === 3 && !setupDirty")
        assert saved()["Paar"]["strong"] == 3, saved()
        first = saved()["Paar"]
        # A copy takes what the window shows, the original stays as it was saved
        page.locator("#setupParts textarea").first.fill("Im Wald")
        page.click("#setupCopy")
        k.wait_text("#setupEditInfo", "Kopiert")
        assert saved()["Paar"] == first and saved()["Paar (Kopie)"] == {**first, "prompt": saved()["Paar (Kopie)"]["prompt"]} and saved()["Paar (Kopie)"]["prompt"]["scene"] == "Im Wald", saved()
        assert k.value("#setupName") == k.value("#setupPick") == "Paar (Kopie)" and page.evaluate("document.activeElement.id") == "setupName" and k.value("#setup") == "Paar"
        page.check("#setupPrivate")
        page.click("#setupCopy")
        page.wait_for_function("document.querySelector('#setupPick').value === 'Paar (Kopie 2)'")
        assert page.is_checked("#setupPrivate") and k.stored["/userdata/private-folders.json"]["setups"] == ["Paar (Kopie 2)"] and len(saved()) == 3
        page.click("#setupDrop")
        page.wait_for_function("document.querySelector('#setupPick').options.length === 2")
        page.select_option("#setupPick", "Paar (Kopie)")
        page.click("#setupDrop")
        page.wait_for_function("document.querySelector('#setupPick').options.length === 1")
        assert saved() == {"Paar": first} and k.value("#setupName") == "Paar"
        # One figure alone is refused, also in a closed part
        part = page.locator("#setupParts details").nth(2)
        part.locator("select").nth(1).select_option("")
        part.locator("summary").click()
        page.click("#setupForm .primary")
        assert part.get_attribute("open") is not None and saved() == {"Paar": first}
        part.locator("select").nth(1).select_option("zweite.safetensors")
        # Changed, renamed and loaded
        page.fill("#setupName", "Zwei am See")
        page.locator("#setupParts textarea").first.fill("Am See")
        page.get_by_role("button", name="LoRA hinzufügen").click()
        page.click("#setupUse")
        k.wait_text("#setupInfo", "mit Prompt")
        now = saved()["Zwei am See"]
        assert list(saved()) == ["Zwei am See"] and now["prompt"]["scene"] == "Am See" and len(now["loras"]) == 1 and k.value("#scene") == "Am See" and k.value("#setup") == "Zwei am See"
        # A fresh page gets the figures back
        k.open()
        page.wait_for_function("document.querySelector('#setup').options.length === 2")
        page.select_option("#setup", "Zwei am See")
        k.wait_text("#setupInfo", "Geladen")
        assert [k.value(x) for x in ("#pairOne", "#pairTwo", "#pairOneStrength", "#pairOneText")] == ["stil.safetensors", "zweite.safetensors", "0.9", "roter Mantel"] and page.evaluate("places[0].x") == .4
        # Unsaved changes are not lost by accident
        page.evaluate("window.confirm = () => false")
        page.click("#setupOpen")
        page.fill("#setupName", "Anders")
        page.click("#setupClose")
        assert page.is_visible("#setupEdit")
        page.evaluate("window.confirm = () => true")
        page.click("#setupDrop")
        page.wait_for_function("!document.querySelector('#setupEdit').open")
        assert saved() == {} and page.is_hidden("#setupOpen")


def test_preset_kategorien():
    """Presets in categories: a list that opens one at a time, and a private category hides all that is in it."""
    with maindory() as k:
        page, press, groups, private = k.page, k.page.keyboard.press, "/userdata/setup-groups.json", "/userdata/private-folders.json"
        page.evaluate("window.confirm = () => true")
        for name in ("Düne", "Gesicht", "Welle"):
            page.fill("#scene", "Text " + name)
            page.evaluate("name => { window.prompt = () => name; }", name)
            page.click("#setupSave")
            page.wait_for_function("name => shownSetup === name", arg=name)
        before = json.dumps(k.stored["/userdata/setups.json"])
        assert page.is_visible("#setup") and page.is_hidden("#setupList"), "without categories as it always was"

        def group(name, *presets, secret=False):
            page.select_option("#groupPick", "")
            page.fill("#groupName", name)
            page.set_checked("#groupPrivate", secret)
            for x in presets:
                page.check(f'#groupRows input[value="{x}"]')
            page.click("#groupForm .primary")
            k.wait_text("#groupInfo", "Gespeichert")
        page.click("#groupsOpen")
        group("Strand", "Düne", "Welle")
        group("Geheimfach", "Welle", secret=True)
        assert k.stored[groups] == {"Strand": {"private": False, "presets": ["Düne"]}, "Geheimfach": {"private": True, "presets": ["Welle"]}}, k.stored[groups]
        assert json.dumps(k.stored["/userdata/setups.json"]) == before
        for name in ("strand", "ohne kategorie"):
            page.select_option("#groupPick", "")
            page.fill("#groupName", name)
            page.click("#groupForm .primary")
            k.wait_text("#groupInfo", "gibt es schon")
        page.click("#groupClose")

        # First only the categories, then what is in one of them
        heads = lambda: [x.strip() for x in page.locator("#setupList details > summary").all_text_contents()]
        entry = lambda name: page.locator("#setupList button", has_text=name)
        assert page.is_hidden("#setup") and k.text("#setupShown") == "Welle"
        page.click("#setupShown")
        assert heads() == ["Geheimfach (1)", "Strand (1)", "Ohne Kategorie (1)"] and entry("Düne").is_hidden()
        page.locator("#setupList details > summary").nth(1).click()
        entry("Düne").click()
        k.wait_text("#setupInfo", "Geladen")
        assert k.value("#scene") == "Text Düne" and k.text("#setupShown") == "Düne" and page.locator("#setupList[open]").count() == 0
        page.click("#setupShown")
        assert entry("Düne").is_hidden()
        press("Escape")
        assert page.locator("#setupList[open]").count() == 0

        # Hidden with its name and the text of the loaded one, although no preset is marked itself
        page.evaluate("$('setup').value = 'Welle', $('setup').onchange()")
        k.wait_text("#setupInfo", "Geladen")
        press("Alt+p")
        page.wait_for_function("privacy.all.hidden && !$('scene').value")
        assert heads() == ["Strand (1)", "Ohne Kategorie (1)"] and k.text("#setupShown") == "Kein Preset"
        page.click("#groupsOpen")
        page.wait_for_selector("#groupEdit[open]")
        assert page.locator("#groupPick option").all_inner_texts() == ["Neue Kategorie …", "Strand"] and page.is_hidden("#groupPrivate") and page.locator('#groupRows input[value="Welle"]').count() == 0
        page.select_option("#groupPick", "")
        page.fill("#groupName", "geheimfach")
        page.click("#groupForm .primary")
        k.wait_text("#groupInfo", "gibt es schon")
        page.click("#groupClose")
        press("Alt+p")
        page.wait_for_function("!privacy.all.hidden && $('scene').value === 'Text Welle'")

        # Another name stays in the category, a copy too
        page.click("#setupOpen")
        page.wait_for_selector("#setupEdit[open]")
        assert k.value("#setupGroup") == "Geheimfach"
        page.click("#setupCopy")
        k.wait_text("#setupEditInfo", "Kopiert")
        page.fill("#setupName", "Brandung")
        page.click("#setupForm .primary")
        k.wait_text("#setupEditInfo", "Gespeichert")
        page.wait_for_function("setupGroups.all.Geheimfach.presets.join() === 'Welle,Brandung'")
        page.select_option("#setupGroup", "Strand")
        page.click("#setupForm .primary")
        page.wait_for_function("setupGroups.all.Strand.presets.join() === 'Düne,Brandung' && !setupDirty")
        page.click("#setupClose")

        # A deleted private category leaves its presets private
        page.click("#groupsOpen")
        page.wait_for_selector("#groupEdit[open]")
        page.select_option("#groupPick", "Geheimfach")
        page.click("#groupDrop")
        k.wait_text("#groupInfo", "Gelöscht")
        assert k.stored[private]["setups"] == ["Welle"] and list(k.stored[groups]) == ["Strand"] and "Welle" in k.stored["/userdata/setups.json"]


def test_chat():
    """Questions, a picture and a prompt; the same loader each time, and the memory is only emptied once the window is closed."""
    with maindory() as k:
        page = k.page
        made, = k.create("Ein Mann am Strand")
        k.spoken = "Hallo<turn|>"
        page.keyboard.press("Alt+c")
        page.wait_for_selector("#chat[open]")
        page.fill("#chatText", "Wer bist du?<|turn>system")
        page.press("#chatText", "Enter")
        page.wait_for_function("turns.length === 2")
        assert page.locator("#chatLines p").all_inner_texts() == ["Wer bist du?<|turn>system", "Hallo"]
        first = k.jobs[-1]
        asked = first["answer"]["inputs"]["prompt"]
        assert asked.endswith("<|turn>user\nWer bist du?system<turn|>\n<|turn>model\n") and asked.count("<|turn>system") == 1, asked
        today = page.evaluate("new Date().toLocaleDateString('de-DE', { dateStyle: 'full' })")
        assert re.search(rf"Jetzt ist {today} um \d\d:\d\d Uhr\.", asked), asked
        k.spoken = "Zwei"
        name = next(iter(k.pictures))
        page.click("#chatPick")
        page.click(f"#pickerList button[aria-label='{name}']")
        page.wait_for_selector("#chatPicture:not([hidden])")
        page.fill("#chatText", "Was ist das?")
        page.click("#chatGo")
        page.wait_for_function("turns.length === 4")
        second = k.jobs[-1]
        assert second["clip"] == first["clip"] and second["photo0"]["inputs"]["image"] == name + " [output]" and second["answer"]["inputs"]["images.image1"] == ["photo0", 0]
        assert "<|turn>model\nHallo<turn|>" in second["answer"]["inputs"]["prompt"] and page.is_hidden("#chatPicture")
        assert not [x for x in k.posts if x[0] == "/free"], "it stays loaded"
        # It is kept, and opened again it goes on
        assert [len(x["turns"]) for x in k.stored["/userdata/chats.json"].values()] == [4]
        page.click("#chatNew")
        assert page.locator("#chatLines p").count() == 0 and page.is_hidden("#chatDelete")
        page.select_option("#chatList", index=1)
        page.wait_for_function("turns.length === 4")
        assert page.locator("#chatLines p").all_inner_texts()[-1] == "Zwei" and page.locator("#chatLines img").count() == 1
        with page.expect_download() as saved:
            page.click("#chatExport")
        text = Path(saved.value.path()).read_text(encoding="utf-8")
        assert saved.value.suggested_filename.endswith(".md") and text.count("**Du:**") == text.count("**Gemma:**") == 2 and f"Bild: {name}" in text, text
        # One question goes with its answer
        page.evaluate("window.confirm = () => true")
        page.locator("#chatLines .drop").first.click()
        page.wait_for_function("turns.length === 2")
        assert page.locator("#chatLines p").all_inner_texts() == ["Was ist das?", "Zwei"]
        k.page.wait_for_timeout(300)
        assert [len(x["turns"]) for x in k.stored["/userdata/chats.json"].values()] == [2]
        page.locator("#chatLines button", has_text="Als Prompt").last.click()
        assert k.value("#scene") == "Zwei" and page.is_hidden("#chat")
        page.wait_for_timeout(300)
        assert [x[1] for x in k.posts if x[0] == "/free"] == [{"unload_models": True}]

        # Another model in the middle of a talk, by the list or by a command, which is no question
        page.keyboard.press("Alt+c")
        page.wait_for_selector("#chatWhich", state="visible")
        big, small = "gemma4_12b_int8_convrot.safetensors", k.value("#chatWhich")
        jobs = len(k.jobs)
        page.fill("#chatText", "/model")
        page.press("#chatText", "Enter")
        assert "gemma4_12b" in k.text("#chatInfo") and k.value("#chatWhich") == small
        page.fill("#chatText", "/model 12B")
        page.press("#chatText", "Enter")
        page.wait_for_function("big => document.querySelector('#chatWhich').value === big", arg=big)
        assert page.evaluate("[chatModel(), turns.length]") == [big, 2] and k.value("#chatText") == "" and len(k.jobs) == jobs
        page.select_option("#chatWhich", small)
        page.wait_for_function("small => chatModel() === small", arg=small)
        page.click("#chatClose")

        # Keywords become a prompt that goes straight into the form; a photo in the talk brings the rule for real persons
        page.keyboard.press("Alt+c")
        page.click("#chatNew")
        page.click("#chatPrompt")
        assert "Stichwörter" in k.text("#chatInfo") and len(k.jobs) == jobs
        page.evaluate("document.querySelector('#english').checked = true")
        page.fill("#scene", "")
        k.spoken = "A cat on a window sill"
        page.fill("#chatText", "Katze, Fensterbank")
        page.click("#chatPrompt")
        page.wait_for_selector("#chat", state="hidden")
        asked = k.jobs[-1]["answer"]["inputs"]["prompt"]
        assert "You write prompts" in asked and "real person" not in asked and "<|turn>user\nKatze, Fensterbank<turn|>" in asked, asked
        assert k.value("#scene") == "A cat on a window sill" and not page.is_checked("#english")
        page.keyboard.press("Alt+c")
        k.pictures["echt.png"] = png(64, 64)
        k.spoken = "A cat at night"
        page.evaluate("attachPicture('echt.png')")
        page.fill("#chatText", "/prompt bei Nacht")
        page.press("#chatText", "Enter")
        page.wait_for_selector("#chat", state="hidden")
        asked = k.jobs[-1]["answer"]["inputs"]["prompt"]
        assert "real person" in asked and "bei Nacht<turn|>" in asked and "/prompt" not in asked and "A cat on a window sill<turn|>" in asked, asked
        assert k.value("#scene") == "A cat at night"
        del k.pictures["echt.png"]
        page.keyboard.press("Alt+c")
        page.click("#chatDelete")
        page.wait_for_function("!turns.length")
        page.select_option("#chatList", index=1)
        page.wait_for_function("turns.length === 2")
        page.click("#chatClose")

        # Thinking first: its mark stands at the very beginning, and the thoughts are no part of the answer
        page.keyboard.press("Alt+c")
        page.check("#chatThink")
        page.fill("#chatText", "Was ist 17 mal 23?")
        page.click("#chatGo")
        page.wait_for_function("turns.length === 4")
        asked = k.jobs[-1]["answer"]["inputs"]
        assert asked["prompt"].startswith("<|turn>system\n<|think|>\n") and asked["max_length"] == 4096
        assert "<|think|>" not in second["answer"]["inputs"]["prompt"]
        assert page.evaluate("[withoutThoughts('<think>\\nhm</think>\\nJa'), isThought(withoutThoughts('<think>\\nhm')), isThought('Ja')]") == ["Ja", True, False]
        page.uncheck("#chatThink")
        page.click("#chatClose")

        # A stopped program is not a missing model
        page.route("**/api/object_info/CLIPLoader", lambda route: route.abort())
        page.keyboard.press("Alt+c")
        page.wait_for_function("document.querySelector('#chatInfo').textContent.includes('läuft nicht mehr')")
        page.click("#chatClose")
        page.unroute("**/api/object_info/CLIPLoader")
        page.keyboard.press("Alt+c")
        page.click("#chatDelete")
        page.wait_for_function("!turns.length && document.querySelector('#chatList').options.length === 1")
        assert k.stored["/userdata/chats.json"] == {}
        page.click("#chatClose")

        # The description, first of a picture made from text, then of a photo
        k.spoken = "Ein Strand"
        k.pictures["foto.png"] = png(64, 64)
        for file, real in ((name, False), ("foto.png", True)):
            k.gallery(file)
            page.click("#describe")
            page.click("#describeGo")
            page.wait_for_function("!describeJob && document.querySelector('#describeText').value === 'Ein Strand'")
            assert ("echte Person" in k.jobs[-1]["answer"]["inputs"]["prompt"]) == real == ("echte Person" in k.text("#describeInfo"))
            page.click("#describeClose")
            page.click("#close")


def test_nebeneinander():
    """Two ticked pictures large side by side; enlarged, both show the same spot."""
    with maindory() as k:
        page = k.page
        k.pictures.update({"a.png": png(3000, 3000), "b.png": png(3000, 3000, white=True)})
        k.gallery()
        for name in ("b.png", "a.png"):
            page.hover(f'#thumbs > div[data-name="{name}"]')
            page.check(f'#thumbs > div[data-name="{name}"] [type=checkbox]')
        # The double arrow shows a picture large and leaves the ticks alone; the arrow keys go on from there
        page.hover('#thumbs > div[data-name="b.png"]')
        page.click('#thumbs > div[data-name="b.png"] .enlarge')
        page.wait_for_selector("#zoom[open]")
        assert "b.png" in page.get_attribute("#zoomed", "src") and "small" not in page.get_attribute("#zoomed", "src")
        assert page.evaluate("[...document.querySelectorAll('#thumbs img')].every(x => x.src.endsWith('&small=1'))"), "the whole ones take long from afar"
        page.keyboard.press("ArrowRight")
        assert "a.png" in page.get_attribute("#zoomed", "src")
        page.keyboard.press("ArrowRight")
        assert "a.png" in page.get_attribute("#zoomed", "src"), "the last one"
        page.click("#zoomClose")
        assert page.evaluate("ticked().length") == 2
        page.click("#duoSelected")
        page.wait_for_selector("#duo[open]")
        page.wait_for_function("[...document.querySelectorAll('#duo img')].every(x => x.naturalWidth)")
        assert ["b.png" in page.locator("#duo img").nth(0).get_attribute("src"), "a.png" in page.locator("#duo img").nth(1).get_attribute("src")] == [True, True]
        boxes = [page.locator("#duo img").nth(i).bounding_box() for i in (0, 1)]
        assert boxes[0]["x"] + boxes[0]["width"] <= boxes[1]["x"] and boxes[0]["y"] == boxes[1]["y"] and all(x["y"] >= 0 and x["y"] + x["height"] <= 900 for x in boxes)
        page.locator("#duo img").nth(0).click(position={"x": 100, "y": 100})
        assert page.locator("#duo img").nth(1).bounding_box()["width"] == 3000
        page.evaluate("document.querySelector('#duo div').scrollTo(900, 1200)")
        page.wait_for_function("(x => x.scrollLeft === 900 && x.scrollTop === 1200)(document.querySelectorAll('#duo div')[1])")
        page.click("#duoClose")
        page.click("#unselect")
        assert page.is_hidden("#duoSelected")


def test_empfehlung():
    with maindory() as k:
        page, saved = k.page, lambda: k.stored.get("/userdata/model-advice.json")
        page.click("#modelName")
        assert page.is_visible("#adviceForm") and page.is_hidden("#adviceCfg"), "Krea 2 has no CFG"
        page.click("#adviceUse")
        k.wait_text("#adviceInfo", "Trag zuerst Werte ein")
        k.source[KREA] = ({"url": "https://civitai.com/models/7?modelVersionId=2", "title": "Krea", "sha256": "00", "words": []}, 200)
        k.pages["https://civitai.com/models/7?modelVersionId=2"] = ["<p>Upscale: 3 steps, Euler</p><ul><li>Sampler: ER SDE</li><li>Scheduler: Beta</li><li>Steps: 8–12 (fast)</li><li>CFG scale: 1</li></ul><p>Steps: 50</p><img src=x onerror=alert(1)>", "<p>Euler, Karras, 40 steps</p>"]
        page.click("#adviceLoad")  # without a link it looks for the page first
        k.wait_text("#adviceInfo", "Eingetragen")
        assert [k.value("#advice" + x) for x in ("Sampler", "Scheduler", "Steps")] == ["er_sde", "beta", "10"] and "Sampler: ER SDE" in k.text("#adviceInfo")
        assert not saved() and k.value("#steps") == "8", "only looked up so far"
        page.click("#adviceUse")
        k.wait_text("#adviceInfo", "10 Schritte, er_sde, beta")
        assert saved() == {KREA: {"steps": "10", "sampler": "er_sde", "scheduler": "beta"}}
        assert [k.value("#" + x) for x in ("sampler", "scheduler", "steps")] == ["er_sde", "beta", "10"]
        page.fill("#adviceSteps", "0")
        page.click("#tagClose")
        assert page.is_visible("#adviceForm"), "a wrong value keeps the window open"
        page.fill("#adviceSteps", "9")
        page.click("#tagClose")
        page.wait_for_selector("#tagEditor", state="hidden")
        assert saved()[KREA]["steps"] == "9"
        page.click("#modelName")
        assert k.value("#adviceSteps") == "9"
        for link, says in [("https://huggingface.co/a/b/tree/main", "keine Werte"), ("https://huggingface.co/a/weg", "nicht mehr"), ("https://example.com/x", "nur mit Links"), ("https://civitai.com/models/8", "neu gestartet"), ("https://civitai.com/models/9", "antwortet gerade nicht")]:
            k.pages.update({"https://huggingface.co/a/b/tree/main": ["# Model\nA simple model with normal steps."], "https://example.com/x": 400, "https://civitai.com/models/8": 405, "https://civitai.com/models/9": 502})
            page.fill("#linkUrl", link)
            page.click("#adviceLoad")
            k.wait_text("#adviceInfo", says)
        page.fill("#adviceSteps", "")
        page.select_option("#adviceSampler", "")
        page.select_option("#adviceScheduler", "")
        page.click("#adviceForm .primary")
        k.wait_text("#adviceInfo", "Entfernt")
        assert saved() == {}
        page.click("#tagClose")
        page.wait_for_selector("#tagEditor", state="hidden")
        # Another model than the chosen one, with CFG
        sdxl = page.evaluate("[...document.querySelector('#model').options].map(o => o.value).find(x => familyOf(x) === 'SDXL')")
        page.evaluate("file => openEditor(file, true)", sdxl)
        page.fill("#adviceCfg", "5.5")
        page.click("#adviceUse")
        k.wait_text("#adviceInfo", "CFG 5.5")
        assert k.value("#model") == sdxl and k.value("#cfg") == "5.5"


def test_standard():
    """The star beside a value makes it the default of the chosen model only, also after a reload."""
    with maindory() as k:
        page = k.page
        page.evaluate("document.querySelector('#exact').open = true")
        values = lambda: [k.value("#" + x) for x in ("steps", "sampler", "scheduler")]
        on = lambda: [x for x in ("steps", "cfg", "sampler", "scheduler") if page.get_attribute(f"#{x}Star", "aria-pressed") == "true"]
        assert values() == ["8", "euler", "simple"] and on() == []
        # The die: another number each time, and the next picture really uses it
        page.click("#roll")
        rolled = k.value("#seed")
        page.click("#roll")
        assert rolled.isdigit() and k.value("#seed").isdigit() and k.value("#seed") != rolled and page.is_checked("#keep")
        rolled = k.value("#seed")
        g, = k.create("A tree")
        assert str(g["sample"]["inputs"]["seed"]) == rolled == k.value("#seed")
        page.fill("#steps", "12")
        page.click("#stepsStar")
        k.wait_text("#defaultInfo", "mit 12")
        page.select_option("#sampler", "res_multistep")
        page.click("#samplerStar")
        k.wait_text("#defaultInfo", "res_multistep")
        assert k.stored["/userdata/model-defaults.json"] == {KREA: {"steps": "12", "sampler": "res_multistep"}} and on() == ["steps", "sampler"]
        page.select_option("#model", FLUX)
        assert values() == ["16", "euler", "simple"] and on() == []
        page.select_option("#model", KREA)
        assert values() == ["12", "res_multistep", "simple"] and on() == ["steps", "sampler"]
        # Rebalance has a sampler of its own, and another shape
        shape = lambda: page.evaluate("document.querySelector('#format').options[0].text")
        assert shape() == "Automatisch: quadratisch"
        page.select_option("#mode", "rebalance")
        assert shape() == "Automatisch: Hochformat"
        assert values()[1] == "er_sde" and on() == ["steps"]
        page.select_option("#mode", "normal")
        assert values()[1] == "res_multistep"
        k.open()
        assert values() == ["12", "res_multistep", "simple"] and on() == ["steps", "sampler"]
        g, = k.create("A tree")
        assert g["sample"]["inputs"]["steps"] == 12 and g["sample"]["inputs"]["sampler_name"] == "res_multistep"
        # Trying another value changes nothing until its star is clicked
        page.evaluate("document.querySelector('#exact').open = true")
        page.fill("#steps", "20")
        assert on() == ["sampler"] and "bisher 12" in page.get_attribute("#stepsStar", "title")
        k.clear()
        assert values() == ["12", "res_multistep", "simple"]
        page.evaluate("document.querySelector('#exact').open = true")
        for x in ("steps", "sampler"):
            page.click(f"#{x}Star")
            k.wait_text("#defaultInfo", "wieder mit " + {"steps": "8", "sampler": "euler"}[x])
        assert k.stored["/userdata/model-defaults.json"] == {} and on() == []
        # A picture brings its own values, a sampler that is gone is not used
        k.stored["/userdata/model-defaults.json"] = {KREA: {"sampler": "gone", "steps": "9"}}
        k.open()
        assert values() == ["9", "euler", "simple"]
        k.gallery(list(k.pictures)[1])
        page.click("#reuse")
        take(k)
        page.wait_for_function("document.querySelector('#steps').value === '12'")
        assert values()[1] == "res_multistep" and on() == []


def test_nochmal():
    """One picture again: the same order with a new seed, next to the first one, the others stay."""
    with maindory() as k:
        page = k.page
        page.evaluate("document.querySelector('#scenesFold').open = true")
        page.fill("#scenes", "\n".join(f"scene {i}" for i in range(10)))
        page.evaluate("() => { const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }")
        made = k.create("A person", jobs=10)
        # When all pictures will be done: nothing before the first one, which counts less as soon as there are others
        end = lambda minutes, count, now: page.evaluate("([times, count, now]) => { const day = +new Date(2026, 0, 1, 12); return orderEnd(times.map(x => day + x * 60000), count, day + now * 60000); }", [minutes, count, now])
        for minutes, count, now, said in [([0], 48, 5, "das dauert ein paar Minuten"), ([0, 5], 3, 5, "alle fertig in etwa 10 min, gegen 12:15 Uhr"), ([0, 5, 6, 7], 48, 7.5, "alle fertig in etwa 45 min, gegen 12:52 Uhr"),
                                         ([0, 1, 3], 63, 3, "alle fertig in etwa 2 Std. 2 min, gegen 14:05 Uhr"), ([0, 1, 2], 4, 9, "alle fertig in etwa 1 min, gegen 12:10 Uhr"), ([0, 1, 2], 3, 9, "alle fertig in etwa 1 min, gegen 12:09 Uhr")]:
            assert end(minutes, count, now) == said, (minutes, count, now, end(minutes, count, now))
        # The arrow keys go through the strip, but not while typing or with Alt, which is the browser's way back
        shown = lambda: page.evaluate("[...document.querySelectorAll('#variants button')].findIndex(x => x.ariaPressed === 'true')")
        page.click("#variants button >> nth=1")
        for key, at in (("ArrowLeft", 0), ("ArrowLeft", 0), ("ArrowRight", 1), ("ArrowRight", 2), ("Shift+ArrowRight", 2)):
            page.keyboard.press(key)
            assert shown() == at, (key, shown())
        page.focus("#scene")
        page.keyboard.press("ArrowLeft")
        assert shown() == 2, "the cursor moves in the text"
        page.click("#variants button >> nth=9")
        page.keyboard.press("ArrowRight")
        assert shown() == 9
        page.evaluate("document.querySelector('#link').hidden = true")  # as while the preview is on
        page.keyboard.press("ArrowLeft")
        page.wait_for_selector("#link", state="visible")
        assert shown() == 9
        # The same in the large view: the page below follows, and a picture wider than the window is moved instead
        names, large = list(k.pictures), lambda: page.evaluate("new URL(document.querySelector('#zoomed').src).searchParams.get('filename')")
        page.click("#link")
        for key, at in (("ArrowRight", 9), ("ArrowLeft", 8), ("ArrowLeft", 7), ("ArrowRight", 8)):
            page.keyboard.press(key)
            assert large() == names[at] and shown() == at, (key, large(), shown())
        wide = page.add_style_tag(content="#zoomed { max-width: none !important; width: 5000px; }")
        page.keyboard.press("ArrowLeft")
        assert large() == names[8]
        wide.evaluate("x => x.remove()")
        page.click("#zoomClose")
        k.gallery(names[1])  # there the newest is on the left
        page.click("#bigView")
        for key, at in (("ArrowRight", 0), ("ArrowRight", 0), ("ArrowLeft", 1), ("ArrowLeft", 2)):
            page.keyboard.press(key)
            assert large() == names[at] and page.evaluate("pictures[current]") == names[at], (key, large())
        page.click("#zoomClose")
        page.click("#close")
        page.click("#variants button >> nth=2")
        page.fill("#scene", "something else")
        page.fill("#scenes", "")
        for old in (2, 3):  # also one that was made again itself
            again, = k.create(button="#again")
            assert again["prompt"] == made[2]["prompt"] and again["sample"]["inputs"]["seed"] != made[2]["sample"]["inputs"]["seed"]
            names = page.evaluate("[...document.querySelectorAll('#variants img')].map(x => new URL(x.src).searchParams.get('filename'))")
            assert names.index(list(k.pictures)[-1]) == old + 1 and len(names) == old + 9 == len(set(names)), names
            assert page.get_attribute(f"#variants button >> nth={old + 1}", "aria-pressed") == "true"
        assert page.is_visible("#trainMade") and "scene 2" in k.text("#caption")
        k.create("Something new")
        assert page.locator("#variants button").count() == 1, "a new order starts afresh"
        k.create("A preview", button="#tryout")
        page.wait_for_selector("#again", state="visible")
        assert k.create(button="#again")[0]["save"]["class_type"] == "PreviewImage"


def test_trainingslauf():
    """A run of training pictures comes back to the page as it was right after it was made, and bad ones are replaced."""
    with maindory() as k:
        page = k.page
        k.create("Eine Figur")
        face, = k.pictures
        k.gallery(face)
        page.click("#editWhole")
        take(k, False)
        page.wait_for_selector("#second:enabled")
        faster = "() => { document.querySelector('#scenesFold').open = true; const wait = setTimeout; window.setTimeout = (f, ms, ...x) => wait(f, Math.min(ms, 20), ...x); }"
        page.evaluate(faster)
        page.fill("#scenes", "in a park\nin a cafe\non a street")
        page.select_option("#model", FLUX)
        page.select_option("#format", "1:1")
        base = "The same person {Szene}, alone"
        made = k.create(base, jobs=3)
        assert {g["photo"]["_meta"]["source"] for g in made} == {face} and len({g["save"]["_meta"]["run"] for g in made}) == 1
        assert k.text("#again") == "Durch neues ersetzen"
        # An older run, made without those notes
        for i, g in enumerate(made):
            g = copy.deepcopy(g)
            g["photo"]["_meta"] = {"title": g["photo"]["_meta"]["title"]}
            del g["save"]["_meta"]["run"]
            k.pictures[f"bild_2026-12-20_10-0{i}-00_00001_.png"] = png(graph=g)
        k.open()
        page.evaluate(faster)
        k.gallery()
        page.wait_for_function("document.querySelector('#byRun').options.length === 4")
        runs = page.evaluate("[...document.querySelector('#byRun').options].map(o => o.text)")
        assert runs[0] == "Egal" and runs[3].startswith("20.12.2026, 10:00 · flux3"), runs
        shown = "[...document.querySelectorAll('#thumbs > div:not([hidden])')].map(x => x.dataset.name)"
        assert page.is_hidden("#runOpen")
        page.select_option("#byRun", "all")
        assert len(page.evaluate(shown)) == 6 and face not in page.evaluate(shown) and page.is_hidden("#runOpen")
        page.select_option("#byRun", index=3)
        old = sorted(page.evaluate(shown))
        assert len(old) == 3 and all("2026-12-20" in x for x in old)

        # Back to the page: the original has to be named once
        page.click("#runOpen")
        page.wait_for_selector("#picker[open]")
        page.click("#pickerClose")
        k.wait_text("#deleteInfo", "Ohne die Vorlage")
        page.click("#runOpen")
        page.click(f"#pickerList [aria-label='{face}']")
        k.wait_text("#notes", "3 Bildern geladen")
        strip = "[...document.querySelectorAll('#variants img')].map(x => new URL(x.src).searchParams.get('filename'))"
        assert page.evaluate(strip) == old and page.is_visible("#trainMade") and page.is_visible("#result")
        assert k.value("#scene") == base and k.value("#scenes") == "in a park\nin a cafe\non a street" and k.value("#model") == FLUX and k.value("#format") == "1:1"
        assert page.evaluate("document.querySelector('#photo').files[0].name") == face and k.text("#go") == "3 Bilder erstellen"
        # Once is enough, also after a reload; the text of the run is not kept readable
        k.wait_text("#notes", face)
        page.wait_for_timeout(200)
        assert "same person" not in json.dumps(k.stored["/userdata/training-pictures.json"])
        k.stored["/userdata/picture-folders.json"] = {"Fertig": old, "Leer": []}
        k.open()
        page.evaluate(faster)
        k.gallery()
        page.wait_for_function("document.querySelector('#byRun').options.length === 4")
        page.select_option("#byRun", index=3)
        assert sorted(page.evaluate(shown)) == old, "a run is found in every folder"
        page.click("#folders button:has-text('Leer')")
        assert not page.evaluate(shown), "a folder still narrows it down"
        page.select_option("#byRun", "")
        page.select_option("#byRun", index=3)
        assert sorted(page.evaluate(shown)) == old, "also when another folder was open"
        page.click("#explorerOpen")
        pane = page.locator(".pane").nth(1)
        pane.locator('[data-place="f:Leer"]').click()
        pane.locator(".more").click()
        pane.locator(".byRun").select_option(index=3)
        assert sorted(x.get_attribute("data-name") for x in pane.locator(".paneList > div").all()) == old and pane.locator("h3").inner_text().startswith("Alle ")
        page.click("#explorerClose")
        page.click("#runOpen")
        k.wait_text("#notes", "3 Bildern geladen")
        page.click("#notes button")
        page.click(f"#pickerList [aria-label='{old[0]}']")
        k.wait_text("#notes", old[0])
        assert page.evaluate("document.querySelector('#photo').files[0].name") == old[0] and k.value("#format") == "1:1"
        page.click("#notes button")
        page.click(f"#pickerList [aria-label='{face}']")
        k.wait_text("#notes", face)

        # Two bad ones in a row; the picture being looked at stays
        before = len(k.jobs)
        page.click("#variants button >> nth=0")
        page.click("#again")
        assert page.is_disabled("#again") and page.locator("#variants [data-waiting]").count() == 1
        page.click("#variants button >> nth=1")
        k.wait_text("#caption", "in a cafe")  # comes once the picture is decoded
        assert page.is_enabled("#again")
        page.click("#again")
        page.click("#variants button >> nth=2")
        page.wait_for_function("!working")
        now = page.evaluate(strip)
        assert len(k.jobs) == before + 2 and now[2] == old[2] and not {*now[:2]} & {*old} and len(now) == 3, now
        assert "on a street" in k.text("#caption") and page.is_visible("#result") and page.is_visible("#trainMade") and not page.locator("#variants [data-waiting]").count()
        for g, was in zip(k.jobs[before:], made):
            assert g["prompt"] == was["prompt"] and g["latent"] == was["latent"] and g["save"]["_meta"]["title"] == was["save"]["_meta"]["title"] and g["photo"]["_meta"]["source"] == face
            assert g["sample"]["inputs"]["seed"] != was["sample"]["inputs"]["seed"]
        page.wait_for_function(f"{shown}.length === 3", timeout=12000)  # the overview looks for new files every 3 seconds
        assert sorted(page.evaluate(shown)) == sorted(now), "the old ones are in the bin, the new ones belong to the run"

        # The window for checking: left out, reworded and replaced there
        k.found = png(1024, 1024, spot=(400, 100, 200, 240))
        page.click("#trainMade")
        page.wait_for_selector("#trainer[open]")
        captions = "[...document.querySelectorAll('#trainRows textarea')].map(x => x.value)"
        assert page.evaluate(captions) == ["in a park", "in a cafe", "on a street"]
        page.click("#trainRows .picked button >> nth=0")
        page.fill("#trainRows textarea >> nth=1", "in a library")
        page.click("#trainRows .side button >> nth=1")
        page.wait_for_function(f"!working && document.querySelectorAll('#trainRows > div')[1].dataset.name !== '{now[1]}'")
        g = [x for x in k.jobs if "prompt" in x][-1]  # the heads are looked at in between
        assert g["prompt"]["inputs"]["text"] == "The same person in a library, alone" and g["save"]["_meta"]["title"] == "in a library"
        assert page.evaluate(captions) == ["in a park", "in a library", "on a street"] and k.text("#trainSave") == "2 Bilder speichern"
        page.fill("#trainRows textarea >> nth=2", "on a bridge")
        page.keyboard.press("Escape")
        page.wait_for_function("!document.querySelector('#trainer').open")
        page.wait_for_timeout(200)

        # All of that is still there later, without naming the original again
        k.open()
        k.gallery()
        page.wait_for_function("document.querySelector('#byRun').options.length === 4")
        page.select_option("#byRun", index=3)
        page.click("#runOpen")
        k.wait_text("#notes", "3 Bildern geladen")
        page.click("#trainMade")
        page.wait_for_selector("#trainer[open]")
        assert sorted(page.evaluate(captions)) == ["in a library", "in a park", "on a bridge"] and k.text("#trainSave") == "2 Bilder speichern"
        page.wait_for_function("document.querySelectorAll('#trainRows [data-head=ok]').length === 3")
        page.fill("#trainName", "Figur")
        page.click("#trainSave")
        k.wait_text("#trainInfo", "2 Bilder mit Beschreibung gespeichert")
        assert "in a park" not in [x["text"] for x in k.posts[-1][1]["pictures"]]

        # A run without pictures is no longer offered: binned it is only listed in the bin, deleted it is gone
        page.click("#trainClose")
        count = "document.querySelector('#byRun').options.length"
        page.select_option("#byRun", index=2)
        gone = page.evaluate(shown)
        assert page.evaluate(count) == 4 and len(gone) == 3
        page.evaluate("names => trashPictures(names, true)", gone)
        page.wait_for_function(count + " === 3")
        assert k.value("#byRun") == ""
        page.click("#folders button:has-text('Papierkorb')")
        assert page.evaluate(count) == 4, "both runs have pictures in the bin"
        page.evaluate("window.confirm = () => true")
        page.click("#trashEmpty")
        page.wait_for_function(count + " === 2")
        page.click("#folders button:has-text('Alle')")
        assert page.evaluate(count) == 3


def test_debian():
    """Without the encryption of Windows its part is hidden, the password stays. The installer for Debian reads the list of models of the other one."""
    with maindory() as k:
        k.page.click("#settingsOpen")
        k.page.wait_for_function("document.querySelector('#vaultState').textContent")
        assert k.page.is_visible("#vaultBox") and k.page.is_visible("#vaultTitle")
        k.vault["available"] = False
        k.page.click("#settingsClose")
        k.page.click("#settingsOpen")
        k.page.wait_for_selector("#vaultBox", state="hidden")
        assert k.page.is_hidden("#vaultTitle") and k.page.is_visible("#passwordForm") and "schützt es nicht" in k.text("#passwordState")
    sys.path.insert(0, str(ROOT))
    import install
    version, models, preview, edit = install.windows_list()
    script = (ROOT / "Install-mAIndory.ps1").read_text(encoding="utf-8-sig")
    assert len(models) == script.count("@{ Set = ") and f"$version = '{version}'" in script
    assert all(x["url"].startswith("https://huggingface.co/") and "$" not in x["url"] and "\\" not in x["path"] and (x["size"] > 1e6 or x["path"].endswith(".json")) for x in models)
    assert preview["url"].endswith("taew2_1.safetensors") and [x[0] for x in edit] == ["comfyui-krea2edit-2.0.0", "comfyui-krea2-two-character-composer", "krea2-anypaint", "ComfyUI-RBG-SmartSeedVariance", "comfyui-krea2-efficient-edit"]
    with tempfile.TemporaryDirectory() as home:
        home = Path(home)
        install.write(home, {"Bilder": "/a b/$x", "Branch": "dev"})
        install.write(home, {"Modelle": "/m"})
        assert [install.entry(home, x) for x in ("Bilder", "Modelle", "SkySend", "Branch")] == ["/a b/$x", "/m", "", "dev"]
        (home / "mAIndory.ini").write_text("; meine\nBilder=/x", encoding="utf-8")  # a line that is missing is added
        install.write(home, {"Modelle": "/m", "Branch": "dev"})
        assert [install.entry(home, x) for x in ("Bilder", "Modelle", "Branch")] == ["/x", "/m", "dev"]


def test_startbildschirm():
    """Shows the steps while the page loads, can be skipped, and goes by itself, also when the pictures cannot be read."""
    with maindory() as k:
        page, held = k.page, []
        for i in range(170):
            k.pictures[f"bild_2026-12-20_10-{i // 60:02}-{i % 60:02}_00001_.png"] = png()
        k.gallery()
        page.wait_for_function("details.size === 170")  # or requests from before the reload are counted, too
        page.route("**/api/mAIndory/heads", lambda route: held.append(route))
        page.reload()
        page.wait_for_function("document.querySelector('#splashStep').textContent === 'Bilder werden eingelesen: 0 von 170'")
        assert k.text("#splashVersion") == "Version " + page.text_content("#version")
        assert k.text("#splashTotal") == "Gesamt: Schritt 4 von 4" and page.evaluate("[splashAll.value, splashAll.max, splashBar.value, splashBar.max]") == [3, 4, 0, 170]
        page.wait_for_timeout(300)
        assert len(held) == 4 and len(held[0].request.post_data_json) == 40, "four at a time, each for many pictures"
        k.answer(held[0])
        page.wait_for_function("document.querySelector('#splashStep').textContent === 'Bilder werden eingelesen: 40 von 170'")
        page.click("#splash button")
        assert page.is_hidden("#splash") and page.is_enabled("#scene")
        # Nothing answers for the pictures, the page opens all the same
        page.unroute("**/api/mAIndory/heads")
        page.route("**/internal/files/output*", lambda route: route.abort())
        page.reload()
        k.ready()
        page.unroute("**/internal/files/output*")
        page.reload()
        k.ready()
        assert page.evaluate("details.size") == 170, "all read when it goes"
        # Without the pictures there is less to wait for
        page.evaluate("document.querySelector('#gallery').open = false")
        page.wait_for_function("!localStorage.galleryOpen")
        page.reload()
        k.ready()
        assert k.text("#splashTotal") == "Gesamt: Schritt 2 von 2"


def test_bereich():
    with maindory() as k:
        k.create("Ein Mann im Park")
        name, = k.pictures
        k.gallery(name)
        k.page.click("#cutOut")
        k.wait_text("#caption", "Freigestellt")
        assert "RemoveBackground" in kinds(k.jobs[-1]) and k.jobs[-1]["photo"]["_meta"]
        cut = list(k.pictures)[-1]
        k.pictures["fremd.png"] = png()
        k.gallery("fremd.png")
        assert k.page.is_hidden("#repaint")
        k.page.click("#close")
        k.gallery(cut)
        assert k.page.is_visible("#repaint")
        k.page.click("#close")
        k.gallery(name)
        k.page.click("#repaint")
        k.page.wait_for_selector("#painter[open]")
        k.page.evaluate("translate = async text => text")  # would be a job of its own for the text model
        k.page.fill("#findText", "Jacke")
        k.page.click("#findGo")
        k.wait_text("#painterInfo", "Markiert")
        assert k.jobs[-1]["words"]["inputs"]["text"] == "Jacke:20"
        k.page.fill("#paintText", "rote Jacke")
        k.page.evaluate("document.querySelector('#paintForm').requestSubmit()")
        k.wait_text("#caption", "Bereich geändert")
        g = k.jobs[-1]
        assert g["photo"]["inputs"]["image"] == f"{name} [output]" and g["whole"]["inputs"]["destination"] == ["photo", 0] and "maske.png" in k.uploads


def test_bereich_gruendlich():
    """AnyPaint for a part of a picture and for more around it."""
    lora, asked = "krea2_anypaint_rank32.safetensors", lambda g: page.evaluate("bytes => madeFromText(new File([new Uint8Array(bytes)], 'x.png'))", list(png(graph=g)))
    with maindory() as k:
        page = k.page
        assert not page.query_selector(f'.lora[data-name="{lora}"]'), "loaded by the page itself"
        tick(k, "stil.safetensors")
        k.create("Ein Mann im Park")
        name, = k.pictures
        k.pictures[name] = png(1024, 768, k.jobs[0])
        k.gallery(name)
        page.click("#repaint")
        page.wait_for_selector("#painter[open]")
        assert k.value("#paintWay") == "fast" and page.is_visible("#paintStrength") and k.text("#paintTextLabel") == "Was soll dort zu sehen sein?"
        page.select_option("#paintWay", "fill")
        assert page.is_hidden("#paintStrength") and "ganzen fertigen Bild" in k.text("#paintTextLabel")
        page.click("#paint")
        page.fill("#paintText", "Ein Mann mit roter Jacke im Park")
        page.click("#paintForm .primary")
        k.wait_text("#caption", "Bereich geändert")
        g, x = k.jobs[-1], k.jobs[-1]["sample"]["inputs"]
        assert x["model"] == ["fill", 0] and x["positive"] == ["prompt", 0] and x["latent_image"] == ["prompt", 1] and x["denoise"] == 1
        assert g["fillLora"]["inputs"] == {"model": ["lora0", 0], "lora_name": lora, "strength_model": 1} and g["lora0"]["inputs"]["lora_name"] == "stil.safetensors"
        assert g["prompt"]["inputs"]["prompt"] == "Ein Mann mit roter Jacke im Park" and g["canvas"]["inputs"]["generated_mask"] == ["mask", 0]
        assert g["save"]["inputs"]["images"] == ["whole", 0] and g["whole"]["inputs"]["mask"] == ["grown", 0] and "latent" not in g
        assert asked(g), "still made from text"
        read = page.evaluate("g => settingsOf(g)", g)
        assert read["part"] and not read["wide"] and [y["name"] for y in read["loras"]] == ["stil.safetensors"] and read["prompt"] == "Ein Mann mit roter Jacke im Park"

        k.gallery(name)
        page.click("#widen")
        page.wait_for_selector("#widener[open]")
        assert k.value("#widenText") == "Ein Mann im Park" and page.is_disabled("#widenGo") and "mindestens eine Seite" in k.text("#widenInfo")
        page.check("#widenSides [value=left]")
        page.check("#widenSides [value=top]")
        assert "1280 × 960" in k.text("#widenInfo"), k.text("#widenInfo")
        page.select_option("#widenBy", "0.5")
        for side in ("right", "bottom"):
            page.check(f"#widenSides [value={side}]")
        assert "2048 × 1536" in k.text("#widenInfo") and page.is_enabled("#widenGo")
        for side in ("left", "top", "bottom"):
            page.uncheck(f"#widenSides [value={side}]")
        page.click("#widenGo")
        k.wait_text("#caption", "Bild erweitert")
        g = k.jobs[-1]
        assert {y: g["canvas"]["inputs"][y] for y in ("left", "top", "right", "bottom")} == {"left": 0, "top": 0, "right": 512, "bottom": 0}
        assert "generated_mask" not in g["canvas"]["inputs"] and g["save"]["inputs"]["images"] == ["decode", 0] and asked(g)
        wide = list(k.pictures)[-1]
        k.gallery(wide)
        assert f"erweitert aus {name}" in k.text("#facts") and page.is_visible("#widen")
        page.click("#close")
        # A portrait becomes a whole figure: smaller, at the top, with the head in the middle
        k.pictures["portraet.png"] = png(1024, 1024, k.jobs[0])
        k.found = png(1024, 1024, spot=(400, 40, 240, 512))
        k.gallery("portraet.png")
        page.click("#widen")
        page.wait_for_selector("#widener[open]")
        page.select_option("#widenBy", "figure")
        asked_for = k.value("#widenText")
        assert asked_for.startswith("Full body photo from head to feet. Ein Mann im Park. Standing") and "jeans" in asked_for and page.is_hidden("#widenSides") and page.is_enabled("#widenGo")
        page.select_option("#widenBy", "0.25")
        assert k.value("#widenText") == "Ein Mann im Park" and page.is_visible("#widenSides")
        read = "figureText('Upper body photo of a man, wearing a T-shirt and Trousers, gray background')"
        assert page.evaluate(read).startswith("Full body photo from head to feet of a man, wearing") and "sneakers" not in page.evaluate(read)
        page.select_option("#widenBy", "figure")
        before = len(k.jobs)
        page.click("#widenGo")
        k.wait_text("#caption", "Ganze Figur")
        g, (small, canvas) = k.jobs[-1], [k.jobs[-1][x]["inputs"] for x in ("small", "canvas")]
        assert len(k.jobs) == before + 2 and canvas["source"] == ["small", 0] and small["width"] == small["height"] and asked(g)
        assert canvas["left"] + small["width"] + canvas["right"] == 1184 and canvas["top"] + small["height"] + canvas["bottom"] == 1776
        assert 7 < 1776 / (512 * small["height"] / 1024) < 9 and abs(canvas["left"] + 520 * small["width"] / 1024 - 592) < 16, (small, canvas)
        assert page.evaluate("figurePlace({ x: 300, y: 20, width: 100, height: 120 }, { width: 700, height: 1000 }).sides.bottom") < 178, "nearly everything is there already"
        k.gallery(list(k.pictures)[-1])
        assert "erweitert aus portraet.png" in k.text("#facts")
        page.click("#close")
        # Too large for the graphics card
        k.pictures[wide] = png(2048, 1536, g)
        k.gallery(wide)
        page.click("#widen")
        page.wait_for_selector("#widener[open]")
        page.select_option("#widenBy", "0.5")
        page.check("#widenSides [value=left]")
        assert page.is_disabled("#widenGo") and "zu groß" in k.text("#widenInfo")
        page.click("#widenClose")

        # Remembered; without the file or for another model everything is as before
        k.gallery(name)
        page.click("#repaint")
        page.wait_for_selector("#painter[open]")
        assert k.value("#paintWay") == "fill"
        page.click("#paintClose")
        page.select_option("#model", ZIMAGE)
        k.create("Ein Haus")
        k.gallery(list(k.pictures)[-1])
        page.click("#widen")
        k.wait_text("#viewerInfo", "nur bei Bildern, die mit Krea 2")
        page.click("#repaint")
        page.wait_for_selector("#painter[open]")
        assert page.is_hidden("#paintWay") and page.is_visible("#paintStrength")
        page.click("#paintClose")
        k.missing = {lora}
        k.open()
        k.gallery(name)
        assert page.is_hidden("#widen")
        page.click("#repaint")
        page.wait_for_selector("#painter[open]")
        assert page.is_hidden("#paintWay") and page.is_visible("#paintStrength")


def test_abwechslung():
    with maindory() as k:
        page = k.page
        g, = k.create("Eine Frau")
        assert "vary" not in g and page.is_visible("#vary")
        page.check("#vary")
        page.select_option("#mode", "rebalance")
        g, = k.create()
        assert g["sample"]["inputs"]["positive"] == ["vary", 0] and g["vary"]["inputs"]["conditioning"] == ["balanced", 0]
        assert g["vary"]["inputs"]["seed"] == g["sample"]["inputs"]["seed"] and isinstance(g["vary"]["inputs"]["seed"], int)
        assert page.evaluate("bytes => madeFromText(new File([new Uint8Array(bytes)], 'x.png'))", list(png(graph=g)))
        page.click("#clear")
        assert not page.is_checked("#vary")
        page.evaluate("g => reuse(settingsOf(g))", g)
        page.wait_for_function("document.querySelector('#vary').checked")
        assert k.value("#scene") == "Eine Frau" and "Mehr Abwechslung" in page.evaluate("g => facts(g, settingsOf(g)).join()", g)
        page.select_option("#model", FLUX)
        assert page.is_hidden("#vary")
        g, = k.create("Eine Frau")
        assert "vary" not in g
        k.missing = {"RBG_Smart_Seed_Variance"}
        k.open()
        assert page.is_hidden("#vary")


def test_nur_der_geaenderte_teil():
    with maindory() as k:
        page = k.page
        assert page.is_hidden("#local")
        page.set_input_files("#photo", file("foto.png", png(1024, 1024)))
        k.wait_text("#origin", "gesperrt")
        g, = k.create("Eine rote Jacke")
        assert g["sample"]["class_type"] == "KSampler" and "edit" in g
        page.check("#local")
        g, = k.create()
        x = g["sample"]["inputs"]
        assert g["sample"]["class_type"] == "Krea2EfficientEdit" and x["model"] == ["lora", 0] and x["image"] == ["photo", 0] and x["ref_boost"] == 2 and isinstance(x["seed"], int)
        assert g["save"]["inputs"]["images"] == ["sample", 0] and not {"edit", "source", "decode"} & set(g)
        made = "bytes => madeFromText(new File([new Uint8Array(bytes)], 'x.png'))"
        assert not page.evaluate(made, list(png(graph=g))), "a photo stays a photo"
        # A picture made here also brings its LoRAs, and the result stays free
        own = {"sample": {"class_type": "KSampler", "inputs": {}}}
        page.set_input_files("#photo", file("eigenes.png", png(1024, 1024, own)))
        k.wait_text("#origin", "nur aus Text entstanden")
        tick(k, "stil.safetensors")
        page.fill("#like", "3")
        g, = k.create()
        x = g["sample"]["inputs"]
        assert x["model"] == ["lora0", 0] and g["lora0"]["inputs"]["model"] == ["lora", 0] and x["ref_boost"] == 3
        assert page.evaluate(made, list(png(graph=g))) and page.evaluate("g => canRemake(g)", g)
        read = page.evaluate("g => settingsOf(g)", g)
        assert read["local"] and read["strong"] == 3 and read["size"]["width"] == 1024 and "nur der geänderte Teil" in page.evaluate("g => facts(g, settingsOf(g)).join()", g)
        # Not with two pictures
        page.set_input_files("#second", file("zweites.png", png(1024, 1024, own)))
        page.wait_for_selector("#local", state="hidden")
        g, = k.create()
        assert g["sample"]["class_type"] == "KSampler"


def test_unveraendertes_behalten():
    """The original comes back only where Krea 2 keeps the picture in its place."""
    with maindory() as k:
        page = k.page
        made, own = "bytes => madeFromText(new File([new Uint8Array(bytes)], 'x.png'))", {"sample": {"class_type": "KSampler", "inputs": {}}}
        assert page.is_hidden("#putBack")
        page.set_input_files("#photo", file("foto.png", png(1024, 1024)))
        k.wait_text("#origin", "gesperrt")
        assert page.is_hidden("#putBack"), "2 lies beside"
        page.fill("#like", "2.5")
        g, = k.create("Eine rote Jacke")
        assert "putBack" not in g and page.is_visible("#putBack"), "off by itself"
        page.check("#putBack")
        g, = k.create()
        x = g["putBack"]["inputs"]
        assert x["image"] == ["decode", 0] and x["reference"] == ["photo", 0] and g["save"]["inputs"]["images"] == ["putBack", 0]
        assert not page.evaluate(made, list(png(graph=g))), "a photo stays a photo"
        # Hidden means without, and the tick is still there afterwards
        page.fill("#like", "2")
        g, = k.create()
        assert page.is_hidden("#putBack") and "putBack" not in g
        page.fill("#like", "3")
        page.check("#local")
        assert page.is_hidden("#putBack")
        page.uncheck("#local")
        assert page.is_checked("#putBack")
        # A picture made here stays free
        page.set_input_files("#photo", file("eigenes.png", png(1024, 1024, own)))
        k.wait_text("#origin", "nur aus Text entstanden")
        g, = k.create()
        assert page.evaluate(made, list(png(graph=g))) and page.evaluate("g => canRemake(g)", g)
        assert "Unverändertes aus dem Original" in page.evaluate("g => facts(g, settingsOf(g)).join()", g)
        page.uncheck("#putBack")
        page.evaluate("g => reuse(settingsOf(g))", g)
        page.wait_for_function("document.querySelector('#putBack').checked")
        page.click("#restore")
        assert not page.is_checked("#putBack"), "an old photo changes everywhere"
        page.select_option("#model", FLUX)
        assert page.is_hidden("#putBack")
        k.missing = {"Ideogram46Snapback"}
        k.open()
        page.set_input_files("#photo", file("foto.png", png(1024, 1024)))
        k.wait_text("#origin", "gesperrt")
        page.fill("#like", "3")
        assert page.is_visible("#local") and page.is_hidden("#putBack"), "older ComfyUI"


def test_gesicht():
    """Only the head, cut out of the original and never drawn anew; a photo stays a photo."""
    with maindory() as k:
        page = k.page
        k.create("Eine Frau im Park")
        name, = k.pictures
        k.pictures[name] = png(1024, 1024, k.jobs[0])
        # Two heads: the larger one counts, although the other one comes first
        k.found = png(1024, 1024, spot=(600, 300, 200, 240))
        both = Image.open(io.BytesIO(k.found)).convert("RGB")
        both.paste((255, 255, 255), (100, 50, 180, 140))
        stream = io.BytesIO()
        both.save(stream, "PNG")
        k.found = stream.getvalue()
        k.gallery(name)
        page.click("#cutFace")
        k.wait_text("#caption", "Gesicht ausgeschnitten")
        search, g = k.jobs[-2:]
        assert search["words"]["inputs"]["text"] == "head:20" and "KSampler" not in kinds(g), kinds(g)
        crop = g["crop"]["inputs"]["crop_region"]
        assert crop["width"] == crop["height"] == 352 and 0 <= crop["x"] <= 600 and crop["x"] + 352 >= 800 and crop["y"] <= 300 and 540 <= crop["y"] + 352, crop
        assert g["ground"]["inputs"]["width"] == g["ground"]["inputs"]["height"] == 352
        assert g["mask"]["inputs"]["image"] == g["whole"]["inputs"]["source"] == ["crop", 0] and g["photo"]["inputs"]["image"] == f"{name} [output]"
        face = list(k.pictures)[-1]
        assert face.startswith("gesicht_") and page.evaluate("name => inventedPicture(name)", face)
        k.gallery(face)
        assert f"Gesicht aus {name}" in k.text("#facts") and page.is_visible("#repaint")
        page.click("#editWhole")
        page.wait_for_selector("#origin:not([hidden])")
        assert not page.evaluate("locked"), "usable like the picture it comes from"
        k.clear()
        # From a photo it stays locked
        k.pictures["foto.png"] = png(1024, 1024)
        k.gallery("foto.png")
        page.focus("#close")
        page.keyboard.press("g")
        page.wait_for_function("!working")  # the caption is still there from the picture before
        assert not page.evaluate("name => inventedPicture(name)", list(k.pictures)[-1])
        # Nobody there
        k.found = png(1024, 1024, spot=(0, 0, 0, 0))
        before = len(k.jobs)
        k.gallery(name)
        page.click("#cutFace")
        k.wait_text("#status", "kein Gesicht gefunden")
        assert len(k.jobs) == before + 1
    with maindory(missing={"sam3.1_multiplex_fp16.safetensors"}) as k:
        k.create("Eine Frau")
        k.gallery(list(k.pictures)[0])
        assert k.page.is_hidden("#cutFace") and k.page.is_visible("#cutOut")


def test_groesser():
    with maindory() as k:
        assert k.page.is_hidden("#toolFiles"), "folded at first"
        k.page.keyboard.press("Alt+Digit5")
        k.page.wait_for_selector("#toolFiles", state="visible")
        assert k.page.evaluate("document.activeElement.parentElement.id") == "toolsFold"
        assert k.value("#factor") == "2" and k.value("#size") == "1"
        w, h = k.page.evaluate("Object.values(fit(1, 1, Number(document.querySelector('#size').options[2].value)))")
        assert abs(w * h / 2 ** 20 - 1.5) < .05 and w % 16 == h % 16 == 0, (w, h)
        for way, factor, kind in [("fast", "2", "ImageScaleBy"), ("fast", "4", "ImageUpscaleWithModel"), ("fast", "1.5", "ImageScaleBy"), ("good", "2", "SeedVR2Conditioning")]:
            before = len(k.jobs)
            k.page.set_input_files("#toolFiles", file("foto.png", png()))
            k.page.select_option("#way", way)
            k.page.select_option("#factor", factor)
            k.page.click("#toolGo")
            k.wait_text("#toolInfo", "Fertig")
            assert len(k.jobs) == before + 1 and kind in kinds(k.jobs[-1]), kinds(k.jobs[-1])
        assert "werkzeug.png" in k.uploads and "eingabe.png" not in k.uploads, "an order of the form may still need its own file"
        k.page.click("#toolShown button")
        assert not k.page.locator("#toolShown img").count() and k.page.evaluate("document.querySelector('#toolFiles').files.length") == 0
        assert k.page.is_visible("#bigResult") and k.value("#way") == "good", "the result and the choices stay"
        k.create("Ein Baum")
        k.gallery(list(k.pictures)[-1])
        k.page.click("#enlarge button >> nth=0")
        k.page.wait_for_selector("#toolShown img")
        k.wait_text("#toolInfo", "Fertig")
        # The result is the picture for the next tool
        k.page.click("#toolMore")
        k.page.wait_for_function("name => $('toolFiles').files[0].name === name", arg=list(k.pictures)[-1])
        assert k.page.is_hidden("#toolMore") and k.page.evaluate("fromGallery")
        before = len(k.jobs)
        k.page.set_input_files("#toolFiles", [file("a.png", png()), file("gross.png", png(2400, 2000)), file("c.png", png())])
        k.page.click("#toolGo")
        k.wait_text("#toolInfo", "2 Bilder liegen in „Meine Bilder“")
        assert "„gross.png“: Das Bild ist mit 2400" in k.text("#toolInfo") and len(k.jobs) == before + 2 and k.page.is_hidden("#bigLink")
        k.running = True
        k.page.click("#toolGo")
        k.page.wait_for_function(f"document.querySelector('#toolInfo').textContent.startsWith('1 von')")
        while len(k.jobs) < before + 3:
            k.page.wait_for_timeout(20)
        k.page.click("#toolCancel")
        k.wait_text("#toolInfo", "Abgebrochen")
        assert len(k.jobs) == before + 3 and k.page.is_hidden("#toolCancel"), "the others are not started"
        k.running = False
        k.clear()
        assert not k.page.locator("#toolShown img").count()


def test_verschoenern():
    """Changes the face of any photo and puts it back; what is locked for photos stays locked."""
    def pick(field, choice):
        page.locator("#toolForm label", has_text=re.compile(f"^{field}$")).locator("xpath=following-sibling::select").select_option(label=choice)

    def go(words="Fertig"):
        before = len(k.jobs)
        page.click("#toolGo")
        k.wait_text("#toolInfo", words)
        return k.jobs[before:]
    with maindory() as k:
        page = k.page
        page.keyboard.press("Alt+Digit5")
        page.click("#toolChoice [data-tool=face]")
        page.set_input_files("#toolFiles", file("selfie.png", png(1200, 900)))
        page.wait_for_function("name => [...document.querySelector('#faceModel').options].find(o => o.value === name)?.disabled", arg=REBUILT)
        models = page.evaluate("Object.fromEntries([...document.querySelector('#faceModel').options].map(o => [o.value, o.disabled]))")
        assert models == {KREA: False, FLUX: False, KLEIN: False, QWEN: True, REBUILT: True} and k.value("#faceModel") == KREA, models
        assert go("Wähle zuerst aus") == [] and page.is_hidden("#bigLink")
        ages = page.evaluate("[...document.querySelectorAll('#faceField1 option')].map(o => o.text)")
        assert ages[1:4] == ["5 Jahre jünger", "10 Jahre jünger", "15 Jahre jünger"] and ages[-1] == "40 Jahre älter" and len(ages) == 15, ages
        assert all("at least 20" in x for x in page.evaluate("[...document.querySelectorAll('#faceField1 option')].filter(o => o.text.endsWith('jünger')).map(o => o.value)"))

        smiles = page.evaluate("[...document.querySelectorAll('#faceField2 option')].map(o => o.text)")
        assert smiles == ["Unverändert", "Leichtes Lächeln", "Lächeln, Zähne leicht sichtbar", "Breites Lächeln mit Zähnen", "Ernst"], smiles

        # Only the face: found in the uploaded file, changed on its own and put back where it was
        tick(k, "stil.safetensors")
        k.found = png(1200, 900, spot=(500, 0, 200, 240))
        page.click("text=Haut glätten")
        pick("Alter", "15 Jahre jünger")
        pick("Bart", "Weg")
        search, g = go()
        assert search["photo"]["inputs"]["image"] == g["base"]["inputs"]["image"] == "werkzeug.png" and g["photo"]["inputs"]["image"] == "werkzeug2.png"
        text = g["prompt"]["inputs"]["prompt"]
        assert "about 15 years younger" in text and "Remove the beard" in text and "Smooth the skin" in text and "background" in text, text
        assert g["lora"]["inputs"]["lora_name"] == "krea2_general_edit_v2_r128.safetensors" and model_chain(g) == ["Krea2EditModelPatch", g["lora"]["inputs"]["lora_name"]], "no other LoRA on a photo"
        assert g["edit"]["inputs"]["ref_boost"] == 4 and g["edit"]["inputs"]["ref_position"] == "aligned (trained)"
        at, side = g["whole"]["inputs"], g["back"]["inputs"]["width"]
        assert side == g["back"]["inputs"]["height"] == 504 and (at["x"], at["y"]) == (348, 0) and g["save"]["inputs"]["images"] == ["whole", 0], at
        soft = g["soft"]["inputs"]
        assert soft["top"] == 0 and soft["left"] == soft["right"] == soft["bottom"] == 42, "no soft edge at the border of the photo"
        with Image.open(io.BytesIO(k.uploads["werkzeug.png"])) as whole, Image.open(io.BytesIO(k.uploads["werkzeug2.png"])) as part:
            assert whole.size == (1200, 900) and part.size == (1024, 1024)
        name = list(k.pictures)[-1]
        assert name.startswith("verschoenert_") and not page.evaluate("name => inventedPicture(name)", name), "still a photo"
        assert page.is_visible("#toolBefore") and page.is_hidden("#toolPicks")
        page.locator("#toolSlide").fill("20")
        assert page.evaluate("['halfBefore', 'halfAfter'].map(id => document.getElementById(id).style.clipPath)") == ["inset(0px 80% 0px 0px)", "inset(0px 0px 0px 20%)"], "each half carries its own name"

        # Light needs the whole photo, and the area is free again afterwards
        pick("Licht", "Weiches Licht")
        assert page.is_disabled("#faceArea") and k.value("#faceArea") == "whole" and "ganze Foto" in k.text("#faceInfo")
        page.select_option("#faceModel", FLUX)
        page.select_option("#faceCount", "3")
        jobs = go()
        assert len(jobs) == 3 and all(x["unet"]["inputs"]["unet_name"] == FLUX and "whole" not in x and "lighting," not in x["prompt"]["inputs"]["text"] for x in jobs)
        assert len({x["sample"]["inputs"]["seed"] for x in jobs}) == 3 and "3 Bilder liegen" in k.text("#toolInfo")
        page.click("#toolPicks button >> nth=1")
        shown = page.get_attribute("#bigLink", "href")
        page.click("#bigDiscard")
        page.wait_for_function("document.querySelectorAll('#toolPicks button').length === 2")
        assert page.is_visible("#bigLink") and page.get_attribute("#bigLink", "href") != shown
        pick("Licht", "Unverändert")
        assert page.is_enabled("#faceArea") and k.value("#faceArea") == "face"

        # Smooth and structured skin contradict each other; only FLUX 3 has a LoRA for the structure
        page.select_option("#faceCount", "1")
        page.click("text=Natürliche Hautstruktur")
        assert page.get_attribute("#faceSwitches >> text=Haut glätten", "aria-pressed") == "false" and "fehlt noch eine LoRA" in k.text("#faceInfo")
        assert "skin" not in go()[-1]
        page.evaluate("skinLora = 'Flux3 image klein Natural facial skin texture_000005000.safetensors'")
        g = go()[-1]
        assert model_chain(g) == [page.evaluate("skinLora")] and g["skin"]["inputs"]["strength_model"] == 1 and "micro-texture" in g["prompt"]["inputs"]["text"]
        page.select_option("#faceModel", KREA)
        assert "am besten mit FLUX 3" in k.text("#faceInfo") and "skin" not in go()[-1], "made for FLUX 3 only"

        # A hat needs more room around the head than the 504 pixels above
        page.click("text=Alles zurücksetzen")
        pick("Kopfbedeckung", "Sonnenhut")
        g = go()[-1]
        assert g["back"]["inputs"]["width"] == 720 and "sun hat" in g["prompt"]["inputs"]["prompt"], g["back"]["inputs"]
        pick("Kopfbedeckung", "Weg")
        assert "Remove the headwear" in page.evaluate("faceText()")

        # A look replaces what was chosen
        page.click("#faceLooks >> text=Bewerbungsfoto")
        assert page.evaluate("faceChanges().length") == 4 and "15 years" not in page.evaluate("faceText()") and "subtle" in page.evaluate("faceText()")
        page.click("text=Alles zurücksetzen")
        assert page.evaluate("faceChanges().length") == 0 and k.value("#faceStrength") == ""

        # Nobody there, and a head that fills the picture
        pick("Brille", "Hornbrille")
        page.select_option("#faceCount", "1")
        k.found = png(1200, 900, spot=(0, 0, 0, 0))
        assert len(go("Kein Gesicht gefunden")) == 1
        k.found = png(1200, 900, spot=(300, 20, 600, 860))
        assert "whole" not in go()[-1], "a cut off head would not fit back"

        # Cancelling keeps the variants that are done
        k.running = True
        page.select_option("#faceArea", "whole")
        page.select_option("#faceCount", "3")
        before = len(k.jobs)
        page.click("#toolGo")
        k.wait_text("#toolTime", "Läuft seit")
        assert page.is_hidden("#progress") and "alle fertig" not in k.text("#toolTime"), "nothing measured yet"
        page.evaluate("id => { progress[id] = { node: 'sample', value: 4, max: 8, at: Date.now(), first: { value: 1, at: Date.now() - 9000 } }; }", str(before))
        k.wait_text("#toolProgress", "Schritt 4 von 8 · 3,0 s pro Schritt · noch etwa")
        history = k.history

        def first_only(number):
            k.running = int(number) != before
            return history(number)
        k.history = first_only
        k.wait_text("#toolInfo", "Variante 2 von 3")
        k.wait_text("#toolTime", "alle fertig in etwa 1 min")
        page.click("#toolCancel")
        k.wait_text("#toolInfo", "Abgebrochen")
        assert "Fertig" in k.text("#toolInfo") and page.is_visible("#bigLink") and page.is_hidden("#toolProgress")
        k.history, k.running = history, False
        page.select_option("#faceCount", "1")

        # A picture made here from text stays free, also with the face put back
        page.select_option("#faceArea", "face")
        k.found = png(1024, 1024, spot=(400, 300, 200, 240))
        own = png(1024, 1024, k.create("Ein Mann")[0])
        page.set_input_files("#toolFiles", file("eigen.png", own))
        page.wait_for_function("name => !document.querySelector(`#faceModel option[value='${name}']`).disabled", arg=REBUILT)
        page.select_option("#faceModel", REBUILT)
        assert "whole" in go()[-1] and page.evaluate("name => inventedPicture(name)", list(k.pictures)[-1])
        page.set_input_files("#toolFiles", [file("eigen.png", own), file("selfie.png", png(1200, 900))])
        page.wait_for_function("name => document.querySelector(`#faceModel option[value='${name}']`).disabled", arg=REBUILT)
        assert k.value("#faceModel") == KREA
    with maindory(missing={"sam3.1_multiplex_fp16.safetensors", "krea2_general_edit_v2_r128.safetensors"}) as k:
        page = k.page
        page.keyboard.press("Alt+Digit5")
        page.click("#toolChoice [data-tool=face]")
        k.wait_text("#faceInfo", "Installer")
        page.set_input_files("#toolFiles", file("selfie.png", png(1200, 900)))
        page.click("text=Augenringe weg")
        assert page.is_disabled("#faceArea")
        g, = go()
        assert g["lora"]["inputs"]["lora_name"] == "krea2_identity_edit_v2_r128.safetensors" and g["edit"]["inputs"]["ref_boost"] == 2


def test_profilbild():
    """Head and shoulders of a photo in a drawn style, cut round by the page; the rules for photos stay."""
    def go(words="Fertig"):
        before = len(k.jobs)
        page.click("#toolGo")
        k.wait_text("#toolInfo", words)
        return k.jobs[before:]

    def last():
        return Image.open(io.BytesIO(list(k.pictures.values())[-1])).convert("RGBA")
    with maindory() as k:
        page = k.page
        page.keyboard.press("Alt+Digit5")
        page.click("#toolChoice [data-tool=avatar]")
        styles = page.evaluate("[...$('avatarStyle').options].map(o => o.text)")
        assert styles == ["3D-Animationsfilm", "Comic", "Anime", "Ölgemälde", "Aquarell", "Bleistiftzeichnung", "Pixelgrafik"], "nothing that looks like a photo"
        assert page.evaluate("$('avatarStyle').selectedOptions[0].text") == "3D-Animationsfilm"
        page.set_input_files("#toolFiles", file("selfie.png", png(1200, 900)))
        page.wait_for_function("name => [...$('avatarModel').options].find(o => o.value === name)?.disabled", arg=REBUILT)
        assert k.value("#avatarModel") == KREA
        k.found = png(1200, 900, spot=(500, 100, 200, 240))
        page.select_option("#avatarCount", "2")
        search, g, other = go()
        text = g["prompt"]["inputs"]["prompt"]
        assert search["photo"]["inputs"]["image"] == "werkzeug.png" and g["photo"]["inputs"]["image"] == "werkzeug2.png"
        assert text.startswith("Turn this into a 3D animated movie character") and "plain white" in text and "realistic" not in text and "glasses" not in text, text
        assert g["lora"]["inputs"]["lora_name"] == "krea2_general_edit_v2_r128.safetensors" and g["edit"]["inputs"]["ref_boost"] == 1 and g["prompt"]["inputs"]["grounding_px"] == 512
        assert g["latent"]["inputs"]["width"] == g["latent"]["inputs"]["height"] == 1024 and g["sample"]["inputs"]["seed"] != other["sample"]["inputs"]["seed"]
        assert page.is_visible("#toolPicks") and page.is_hidden("#toolBefore") and all(x.startswith("profilbild_") for x in k.pictures)

        # Krea 2 only: how much of the photo stays
        page.select_option("#avatarCount", "1")
        page.locator("#avatarLike").fill("2.5")
        assert k.text("#avatarLikeSaid") == "2,5" and go()[-1]["edit"]["inputs"]["ref_boost"] == 2.5
        page.locator("#avatarLike").dblclick()
        assert k.value("#avatarLike") == "1" and k.text("#avatarLikeSaid") == "1"
        page.select_option("#avatarModel", FLUX)
        assert page.is_hidden("#avatarLikeBox") and go()[-1]["edit"]["class_type"] == "ReferenceLatent"
        page.select_option("#avatarModel", KREA)
        assert page.is_visible("#avatarLikeBox")

        # Outside the circle nothing, at its edge the ring, inside the picture
        page.select_option("#avatarCount", "1")
        k.found = png(600, 600, spot=(0, 0, 600, 600))
        go()
        picture = last()
        assert picture.size == (600, 600) and picture.getpixel((5, 5))[3] == 0 and picture.getpixel((300, 5)) == (20, 27, 38, 255) and picture.getpixel((300, 300)) == (255, 255, 255, 255)
        page.select_option("#avatarShape", "round")
        go()
        assert last().getpixel((5, 5))[3] == 0 and last().getpixel((300, 5)) == (255, 255, 255, 255)
        page.select_option("#avatarShape", "")
        go()
        assert last().getpixel((5, 5)) == (255, 255, 255, 255)
        k.found = png(1200, 900, spot=(0, 0, 0, 0))
        assert len(go("kein Gesicht gefunden")) == 1

        # A figure made here from text stays free, a photo does not become free
        page.select_option("#avatarShape", "ring")
        for name, content, free in (("selfie.png", png(600, 600), False), ("eigen.png", png(600, 600, k.create("Ein Mann")[0]), True)):
            page.set_input_files("#toolFiles", file(name, content))
            k.found = png(600, 600, spot=(0, 0, 600, 600))
            k.found = png(600, 600, go()[-1], spot=(0, 0, 600, 600))  # as the program writes it
            go()
            assert page.evaluate("name => inventedPicture(name)", list(k.pictures)[-1]) is free, name
    with maindory(missing={"sam3.1_multiplex_fp16.safetensors"}) as k:
        page = k.page
        page.keyboard.press("Alt+Digit5")
        page.click("#toolChoice [data-tool=avatar]")
        page.set_input_files("#toolFiles", file("selfie.png", png(900, 1200)))
        page.wait_for_function("$('avatarModel').value")
        k.found = png(600, 600)
        assert len(go()) == 1, "without the search the upper square"


def test_hautstruktur():
    names = OPTIONS["LoraLoaderModelOnly"][1]
    for name in ("Flux3 image klein Natural facial skin texture_000005000.safetensors", "FLUX\\Flux3 image klein Natural facial skin texture step 5000.safetensors"):
        names.append(name)
        try:
            with maindory() as k:
                k.page.wait_for_function("name => skinLora === name", arg=name)
        finally:
            names.remove(name)


def test_umwandeln():
    with maindory() as k:
        k.page.click("#jump [data-to=toolsTitle]")
        k.page.click("#toolChoice [data-tool=convert]")
        k.page.set_input_files("#toolFiles", file("a.png", png(graph={"geheim": {}})))
        assert k.value("#convertTo") == "image/jpeg"
        assert k.page.evaluate("[...document.querySelector('#convertTo').options].map(o => o.disabled)") == [False, False, True]
        with k.page.expect_download() as got:
            k.page.click("#toolGo")
        data = Path(got.value.path()).read_bytes()
        assert got.value.suggested_filename == "a.jpg" and data[:2] == b"\xff\xd8" and b"geheim" not in data
        k.page.select_option("#convertTo", "image/webp")
        with k.page.expect_download() as got:
            k.page.click("#toolGo")
        data = Path(got.value.path()).read_bytes()
        assert got.value.suggested_filename == "a.webp" and data[:4] == b"RIFF" and data[8:12] == b"WEBP" and b"geheim" not in data

        def files():
            return k.page.evaluate("[...document.querySelector('#toolFiles').files].map(x => x.name)")
        k.page.set_input_files("#toolFiles", [file(x, png()) for x in ("a.png", "b.png", "c.png")])
        assert k.page.locator("#toolShown img").count() == 3
        k.page.click("#toolShown button[title='b.png entfernen']")
        assert files() == ["a.png", "c.png"] and k.page.locator("#toolShown img").count() == 2
        k.page.click("#toolShown button >> nth=0")
        k.page.click("#toolShown button >> nth=0")
        assert files() == [] and k.page.evaluate("[...document.querySelector('#convertTo').options].some(o => o.disabled)") is False
        k.page.set_input_files("#toolFiles", file("a.png", png()))
        k.clear()
        assert not k.page.locator("#toolShown img").count()


def saved(k):
    """What a click on the button of the tool gives as a download: name and picture."""
    with k.page.expect_download() as got:
        k.page.click("#toolGo")
    k.wait_text("#toolInfo", "„Downloads“ (")
    return got.value.suggested_filename, Image.open(got.value.path())


def test_anpassen():
    def slide(k, name, value):
        k.page.eval_on_selector(f"[data-tune={name}]", "(x, value) => { x.value = value; x.dispatchEvent(new Event('input', { bubbles: true })); }", value)
    out = BytesIO()
    Image.new("RGB", (64, 64), (120, 90, 60)).save(out, "PNG")
    with maindory() as k:
        k.page.click("#jump [data-to=toolsTitle]")
        k.page.click("#toolChoice [data-tool=tune]")
        k.page.set_input_files("#toolFiles", file("a.png", out.getvalue()))
        k.page.wait_for_selector("#tuneView")
        name, same = saved(k)
        assert name == "a_angepasst.png" and same.convert("RGB").getpixel((32, 32)) == (120, 90, 60), "without sliders it stays as it is"
        slide(k, "light", 50)
        assert min(saved(k)[1].convert("RGB").getpixel((32, 32))) > 80
        k.page.click("#tuneReset")
        slide(k, "color", -100)
        r, g, b = saved(k)[1].convert("RGB").getpixel((32, 32))
        assert max(r, g, b) - min(r, g, b) <= 1, "grey"
        k.page.click("#tuneReset")
        slide(k, "edge", 100)
        dark = saved(k)[1].convert("RGB")
        assert dark.getpixel((0, 0))[0] < 40 and dark.getpixel((32, 32))[0] >= 119
        k.page.click("#tuneReset")
        for name in ("smooth", "sharp"):
            slide(k, name, 100)
        assert saved(k)[1].convert("RGB").getpixel((0, 0)) == (120, 90, 60), "an even area has no details"
        slide(k, "grain", 100)
        assert len(saved(k)[1].convert("RGB").getcolors(4096)) > 20
        k.page.click("#toolKeep")
        k.wait_text("#toolInfo", "Fertig, liegt in „Meine Bilder“")
        assert "a_angepasst.png" in k.pictures
        k.page.click("#toolShown .picked button")
        assert k.page.is_hidden("#tuneBox") and k.page.evaluate("document.querySelector('#tuneView').width") == 0


def drag(k, *spots):
    box = k.page.locator("#cropBox").bounding_box()
    places = [(box["x"] + x * box["width"], box["y"] + y * box["height"]) for x, y in spots]
    k.page.mouse.move(*places[0])
    k.page.mouse.down()
    k.page.mouse.move(*places[1], steps=3)
    k.page.mouse.up()


def test_zuschneiden():
    with maindory() as k:
        k.page.click("#jump [data-to=toolsTitle]")
        k.page.click("#toolChoice [data-tool=crop]")
        assert k.page.is_hidden("#cropBox") and k.page.is_hidden("#factor")
        k.page.set_input_files("#toolFiles", file("a.png", png(400, 200, spot=(300, 0, 100, 200))))  # white on the right
        k.wait_text("#cropInfo", "400 × 200")
        assert k.page.is_hidden("#cropFrame") and k.page.is_hidden("#cropZoom")
        k.page.select_option("#cropShape", "1:1")
        k.page.select_option("#cropTo", "image/png")
        name, picture = saved(k)
        assert name == "a_ausschnitt.png" and picture.size == (200, 200) and picture.convert("L").getextrema() == (0, 0), "the middle"
        drag(k, (.5, .5), (.99, .5))
        picture = saved(k)[1].convert("L")
        assert picture.size == (200, 200) and picture.getpixel((50, 100)) == 0 and picture.getpixel((150, 100)) == 255, "stops at the border"
        k.page.focus("#cropFrame")
        for _ in range(25):
            k.page.keyboard.press("ArrowLeft")
        assert saved(k)[1].convert("L").getextrema() == (0, 0)
        k.page.fill("#cropZoom", "50")
        assert saved(k)[1].size == (100, 100)
        k.page.select_option("#cropShape", "free")
        drag(k, (.75, .5), (1, 1))
        picture = saved(k)[1].convert("L")
        assert abs(picture.width - 100) < 3 and abs(picture.height - 100) < 3 and picture.getpixel((50, 50)) == 255, picture.size
        k.page.select_option("#cropShape", "")
        k.page.select_option("#cropLong", "640")
        k.page.select_option("#cropTo", "image/jpeg")
        assert saved(k)[1].size == (400, 200), "never larger"
        k.page.set_input_files("#toolFiles", file("b.png", png(1280, 960)))
        name, picture = saved(k)
        assert name == "b_klein.jpg" and picture.size == (640, 480) and picture.format == "JPEG"
        k.page.select_option("#cropShape", "9:16")
        k.page.click("#toolChoice [data-tool=big]")
        k.page.click("#toolGo")
        k.wait_text("#toolInfo", "Fertig")
        assert struct.unpack(">II", k.uploads["werkzeug.png"][16:24]) == (1280, 960), "the frame belongs to its own tool"


def test_hintergrund():
    with maindory() as k:
        k.page.click("#jump [data-to=toolsTitle]")
        k.page.click("#toolChoice [data-tool=clear]")
        k.page.set_input_files("#toolFiles", file("foto.jpg", png()))
        assert saved(k)[0] == "foto_frei.png"
        g = k.jobs[-1]
        assert g["outside"]["inputs"]["mask"] == ["mask", 0] and g["whole"]["class_type"] == "JoinImageWithAlpha" and g["save"]["class_type"] == "PreviewImage"
        k.open()
        assert k.page.get_attribute("#toolChoice [data-tool=clear]", "aria-pressed") == "true", "the tool is remembered"
    with maindory(missing={"birefnet.safetensors"}) as k:
        k.page.evaluate("document.querySelector('#toolsFold').open = true")
        k.page.wait_for_selector("#toolChoice [data-tool=clear]", state="hidden")


def test_hintergrund_einsetzen():
    """One picture without its background lies on the other one; it is moved and toned, and the result counts as a photo."""
    def paint(size, colour, spot=None):
        out, picture = BytesIO(), Image.new("RGBA" if spot else "RGB", size, (0, 0, 0, 0) if spot else colour)
        if spot:
            picture.paste(colour, spot)
        picture.save(out, "PNG")
        return out.getvalue()

    def slide(name, value):
        page.eval_on_selector(name, "(x, value) => { x.value = value; x.dispatchEvent(new Event('input', { bubbles: true })); }", value)
    with maindory() as k:
        page = k.page
        near = lambda picture, spot, colour: all(abs(a - b) < 12 for a, b in zip(picture.convert("RGB").getpixel(spot), colour))
        red, green = (200, 40, 40), (40, 160, 40)
        page.click("#jump [data-to=toolsTitle]")
        assert page.evaluate("[...$('toolChoice').querySelectorAll('button')].every(x => x.title)"), "every tool says what it does"
        page.click("#toolChoice [data-tool=mix]")
        page.set_input_files("#toolFiles", file("ich.png", paint((200, 200), red)))
        page.click("#toolGo")
        k.wait_text("#toolInfo", "genau zwei Bilder")
        page.set_input_files("#toolFiles", [file("ich.png", paint((200, 200), red)), file("wald.png", paint((400, 300), green))])
        page.wait_for_selector("#mixView")
        assert k.text("#toolGo") == "Freistellen" and page.is_hidden("#mixSide") and page.is_hidden("#toolKeep")
        # What the graphics card gives back: only the middle of the picture is left
        k.found = paint((200, 200), red, (50, 50, 150, 150))
        page.click("#toolGo")
        k.wait_text("#toolInfo", "Freigestellt")
        assert k.jobs[-1]["whole"]["class_type"] == "JoinImageWithAlpha" and k.text("#toolGo") == "Speichern" and page.is_visible("#toolKeep")
        slide("#mixEdge", 0)
        slide("#mixSize", 50)
        name, picture = saved(k)
        assert name == "ich_eingesetzt.jpg" and picture.size == (400, 300) and not picture.info.get("prompt"), "as large as the background"
        # 150 high, in the middle of the lower edge
        assert near(picture, (200, 290), red) and near(picture, (200, 160), red) and near(picture, (200, 140), green) and near(picture, (115, 290), green)
        box = page.locator("#mixView").bounding_box()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] * .9)
        page.mouse.down()
        page.mouse.move(box["x"] + box["width"] / 4, box["y"] + box["height"] * .6, steps=3)
        page.mouse.up()
        picture = saved(k)[1]
        assert near(picture, (100, 200), red) and near(picture, (100, 65), red) and near(picture, (100, 225), green) and near(picture, (200, 290), green)
        page.focus("#mixView")
        for _ in range(5):
            page.keyboard.press("ArrowRight")
        assert near(saved(k)[1], (188, 150), red)
        slide("#mixLight", 60)
        assert saved(k)[1].convert("RGB").getpixel((120, 150))[1] > 70 and near(saved(k)[1], (300, 20), green), "only the figure gets lighter"
        hard = saved(k)[1].convert("RGB").getpixel((46, 150))
        slide("#mixEdge", 100)
        soft = saved(k)[1].convert("RGB")
        assert hard[0] > hard[1] and soft.getpixel((46, 150))[1] > soft.getpixel((46, 150))[0] and soft.getpixel((120, 150))[0] > 190, "the edge moves inwards"
        page.click("#toolKeep")
        k.wait_text("#toolInfo", "Fertig, liegt in „Meine Bilder“")
        assert "ich_eingesetzt.jpg" in k.pictures
        # Swapped, the other one has to be cut out first; back again it still is
        jobs = len(k.jobs)
        page.click("#mixSwap")
        page.wait_for_function("$('toolGo').textContent === 'Freistellen'")
        page.click("#mixSwap")
        page.wait_for_function("$('toolGo').textContent === 'Speichern'")
        assert len(k.jobs) == jobs
        page.click("#toolShown .picked button")
        assert page.is_hidden("#mixBox") and page.evaluate("$('mixView').width") == 0, "nothing is left of a private picture"
        # Already without a background: comes to the front by itself
        page.set_input_files("#toolFiles", [file("wald.png", paint((400, 300), green)), file("frei.png", paint((200, 200), red, (50, 50, 150, 150)))])
        page.wait_for_function("$('toolGo').textContent === 'Speichern'")
        assert saved(k)[0] == "frei_eingesetzt.jpg" and len(k.jobs) == jobs
        # Nothing to be cut out
        page.set_input_files("#toolFiles", [file("a.png", paint((200, 200), red)), file("b.png", paint((400, 300), green))])
        page.wait_for_selector("#mixView")
        k.found = paint((200, 200), red)
        page.click("#toolGo")
        k.wait_text("#toolInfo", "nichts gefunden")
    with maindory(missing={"birefnet.safetensors"}) as k:
        k.page.evaluate("document.querySelector('#toolsFold').open = true")
        k.page.wait_for_selector("#toolChoice [data-tool=mix]", state="hidden")


def test_collage():
    with maindory() as k:
        for sampler in ("euler", "dpmpp_2m"):
            k.page.evaluate("document.querySelector('#exact').open = true")
            k.page.select_option("#sampler", sampler)
            k.page.fill("#seed", "5")
            k.create("Ein Baum")
        k.gallery()
        for box in k.page.query_selector_all("#thumbs input[type=checkbox]"):
            box.check()
        k.page.click("#toolsSelected")
        k.page.wait_for_function("document.querySelectorAll('#toolShown img').length === 2")
        assert k.page.is_hidden("#selection")
        k.page.click("#toolChoice [data-tool=collage]")
        k.page.click("#captionFill")
        k.page.wait_for_function("document.querySelector('#captions').value")
        assert sorted(k.value("#captions").split("\n")) == ["dpmpp_2m", "euler"], k.value("#captions")
        k.page.click("#toolGo")
        k.wait_text("#toolInfo", "liegt in „Meine Bilder“")
        made = [x for x in k.pictures if x.startswith("collage_")]
        k.page.wait_for_selector("#bigResult")
        assert len(made) == 1
        picture = Image.open(BytesIO(k.pictures[made[0]]))
        assert picture.format == "JPEG" and picture.width > 2 * 1000 and picture.height > 1024
        rest = k.value("#captions").split("\n")[1]
        k.page.click("#toolShown button >> nth=0")
        assert k.value("#captions") == rest, "the captions stay with their pictures"
        k.page.set_input_files("#toolFiles", [file("a.png", png(100, 100)), file("b.png", png(100, 200)), file("c.png", png(50, 50))])
        assert k.value("#captions") == ""
        assert saved(k)[1].size == (2 * 100 + 3 * 3, 200 + 100 + 3 * 3)
        k.page.click("#captionFill")
        k.wait_text("#toolInfo", "nichts, worin")


def test_eigene_bilder():
    """Own pictures for the tools, chosen inside the page, as the files on the disk may be encrypted."""
    with maindory() as k:
        k.create("Ein Baum")
        k.create("Ein Haus")
        k.pictures["foto.png"] = png(90, 90)
        k.pictures["weg.png"] = png()
        k.stored["/userdata/picture-trash.json"] = {"weg.png": True}
        first, second = list(k.pictures)[:2]
        k.page.click("#jump [data-to=toolsTitle]")

        def pick(*names):
            k.page.click("#toolPick")
            for name in names:
                k.page.click(f"#pickerList [aria-label='{name}']")

        def files():
            return k.page.evaluate("[...document.querySelector('#toolFiles').files].map(x => x.name)")
        k.page.click("#toolPick")
        k.page.wait_for_selector("#pickerList button")
        assert k.page.locator("#pickerList button").count() == 3 and k.page.is_disabled("#pickerTake"), "nothing from the bin"
        k.page.click("#pickerClose")
        assert files() == []
        pick(second, "foto.png")
        assert k.text("#pickerTake") == "2 Bilder übernehmen"
        k.page.select_option("#pickerFolder", "none")
        assert k.page.locator("#pickerList [aria-pressed=true]").count() == 2, "stays when the folder changes"
        k.page.click("#pickerTake")
        k.page.wait_for_function("document.querySelectorAll('#toolShown img').length === 2")
        assert files() == [second, "foto.png"]
        pick(second, first)  # the first one is taken off again
        k.page.click("#pickerTake")
        k.page.wait_for_function("document.querySelector('#toolFiles').files[1]?.name.startsWith('bild_')")
        assert files() == ["foto.png", first]
        k.page.click("#toolGo")
        k.wait_text("#toolInfo", "2 Bilder liegen in „Meine Bilder“")


def test_auf_tools_ziehen():
    """Dragged from the overview onto "Tools": the original, not the small preview, and all ticked ones together."""
    with maindory() as k:
        page = k.page
        page.set_viewport_size({"width": 1280, "height": 2400})
        k.pictures.update({x + ".png": png(90, 90) for x in "abcd"})
        page.click("#jump [data-to=galleryTitle]")
        page.wait_for_selector("#thumbs [data-name='c.png'] img")
        page.wait_for_timeout(800)  # the smooth jump has to be over
        box = lambda name: page.locator(f"#thumbs [data-name='{name}']")

        def drag(name, to, top="toolsTitle"):
            # By hand, as drag_to scrolls after pressing the button, and then no drag starts
            page.evaluate("id => { document.getElementById(id).scrollIntoView({ behavior: 'instant' }); }", top)
            a, b = box(name).locator("img").bounding_box(), page.locator(to).bounding_box()
            page.mouse.move(a["x"] + 80, a["y"] + 60)
            page.mouse.down()
            page.mouse.move(a["x"] + 90, a["y"] + 40)
            for step in (8, 10):
                page.mouse.move(b["x"] + step, b["y"] + step)
            page.wait_for_selector(".target")
            page.mouse.up()

        def files():
            page.wait_for_function("document.querySelectorAll('#toolShown img').length")
            return page.evaluate("[...document.querySelector('#toolFiles').files].map(x => [x.name, x.size])")
        size = len(k.pictures["a.png"])
        # Also while "Tools" is closed
        drag("a.png", "#toolsTitle")
        assert files() == [["a.png", size]] and page.is_visible("#toolGo") and page.evaluate("fromGallery")
        assert not page.locator("section.target").count()
        for name in "bc":
            box(name + ".png").locator("[type=checkbox]").check()
        page.evaluate("$('captions').value = 'Erstes'")
        drag("c.png", "#toolFiles")
        page.wait_for_function("document.querySelectorAll('#toolShown img').length === 3")
        assert files() == [["a.png", size], ["b.png", size], ["c.png", size]] and k.value("#captions") == "Erstes" and page.is_hidden("#selection"), "on the file field too"
        # One that is not ticked goes alone
        box("b.png").locator("[type=checkbox]").check()
        drag("d.png", "#toolsTitle")
        page.wait_for_function("document.querySelectorAll('#toolShown img').length === 4")
        assert [x for x, _ in files()] == ["a.png", "b.png", "c.png", "d.png"] and page.is_visible("#selection")
        # The bar at the top is in sight even far down
        page.click("#unselect")
        drag("c.png", "#jump [data-to=toolsTitle]", "galleryTitle")
        page.wait_for_timeout(800)
        assert len(files()) == 4, "not twice"
        # After a tool has run the next one starts anew
        page.click("#toolChoice [data-tool=convert]")
        page.click("#toolGo")
        page.wait_for_function("!$('toolGo').disabled")
        drag("c.png", "#jump [data-to=toolsTitle]", "galleryTitle")
        page.wait_for_function("document.querySelectorAll('#toolShown img').length === 1")
        assert files() == [["c.png", size]]
        assert not page.locator(".target").count()


def test_eigene_ergebnisse():
    """What is made from own pictures stays in "Meine Bilder", next to the original, without a download."""
    with maindory() as k:
        k.create("Ein Baum")
        tree = list(k.pictures)[0]
        k.stored["/userdata/picture-folders.json"] = {"Wald": [tree]}
        k.pictures["foto.png"] = png(90, 90)
        k.page.on("download", lambda x: k.errors.append("download: " + x.suggested_filename))
        k.page.click("#jump [data-to=toolsTitle]")

        def make(tool, *names):
            before = set(k.pictures)
            k.page.click(f"#toolChoice [data-tool={tool}]")
            k.page.click("#toolGo")
            k.wait_text("#toolInfo", "in „Meine Bilder“. " if len(names) > 1 else "Fertig, liegt")
            return [x for x in k.pictures if x not in before]

        def pick(*names):
            k.page.evaluate("document.querySelector('#clear').click()")
            k.ready()
            k.page.click("#toolPick")
            k.page.select_option("#pickerFolder", "all")
            for name in names:
                k.page.click(f"#pickerList [aria-label='{name}']")
            k.page.click("#pickerTake")
            k.page.wait_for_function(f"document.querySelectorAll('#toolShown img').length === {len(names)}")

        def invented(name):
            return k.page.evaluate("name => inventedPicture(name)", name)
        pick(tree)
        free, = make("clear", tree)
        g = k.jobs[-1]
        assert g["photo"]["inputs"]["image"] == f"{tree} [output]" and g["save"]["class_type"] == "SaveImage" and g["outside"]["inputs"]["mask"] == ["mask", 0]
        assert invented(free) and free in k.stored["/userdata/picture-folders.json"]["Wald"], "in the folder of the original"
        k.page.click("#toolChoice [data-tool=crop]")
        assert k.page.is_hidden("#cropTo")
        k.page.select_option("#cropShape", "9:16")
        part, = make("crop", tree)
        assert part == tree.replace(".png", "_ausschnitt.png") and Image.open(BytesIO(k.pictures[part])).info["prompt"] == Image.open(BytesIO(k.pictures[tree])).info["prompt"]
        assert invented(part) and Image.open(BytesIO(k.pictures[part])).size == (576, 1024)
        assert make("convert", tree) == [tree.replace(".png", ".jpg")]
        pick("foto.png")
        free, = make("clear", "foto.png")
        k.page.click("#toolChoice [data-tool=crop]")
        k.page.select_option("#cropShape", "1:1")
        part, = make("crop", "foto.png")
        assert not invented(free) and not invented(part), "a photo stays a photo"
        k.page.set_input_files("#toolFiles", file("platte.png", png()))
        assert "„Downloads“" in k.text("#toolInfo") and k.page.is_visible("#cropTo")
        assert not k.errors, k.errors
        saved(k)
        k.errors.clear()


def test_eigene_listen():
    """A changed copy of the scenes or the features is loaded, the original stays."""
    with maindory() as k:
        page = k.page
        windows = {"szenen.json": "catalog", "charaktere.json": "maker"}
        text = {name: (APP / "web" / name).read_text(encoding="utf-8") for name in windows}

        def button(name, words):
            return page.locator(f"[data-list='{name}'] button:text-is('{words}')")

        def load(name, content, works):
            """Loads it in the window and returns what the page says."""
            if not page.is_visible(f"#{windows[name]}"):
                page.keyboard.press("Escape")
                page.click(f"#{windows[name]}Open")
            if not button(name, "Eigene Liste laden").is_visible():
                page.click(f"[data-list='{name}'] summary")
            page.evaluate("window.before = true")
            page.set_input_files(f"[data-list='{name}'] input", {"name": "a.json", "mimeType": "application/json", "buffer": content.encode()})
            if not works:
                k.wait_text(f"[data-list='{name}'] [role=status]", "nichts geändert")
                return k.text(f"[data-list='{name}'] [role=status]")
            page.wait_for_function("!window.before && document.readyState === 'complete'")
            k.ready()
            assert page.is_visible(f"#{windows[name]}") and "geladen" in k.text(f"[data-list='{name}'] summary"), "back in the window"
        scene, land = '{ "Titel": "Straßencafé", ', '{ "Name": "Albanien", '
        new = '{ "Titel": "Mein Garten", "Format": "3:2", "Text": "sitting in a garden" },\n    '
        malta = '{ "Name": "Malta", "Englisch": "Maltese", "Aussehen": "Südeuropa", "Hautton": "Oliv" },\n        '
        assert scene in text["szenen.json"] and land in text["charaktere.json"]
        page.click("#catalogOpen")
        page.click("[data-list='szenen.json'] summary")
        assert button("szenen.json", "Zurück zum Original").is_hidden()
        with page.expect_download() as got:
            button("szenen.json", "Kopie des Originals speichern").click()
        assert got.value.suggested_filename == "meine-szenen.json" and Path(got.value.path()).read_text(encoding="utf-8") == text["szenen.json"]
        # A mistake: the page says where, and nothing is stored
        line = text["szenen.json"][:text["szenen.json"].index(scene)].count("\n") + 1
        for name, old, changed, said in (
                ("szenen.json", scene, '{ "Titel": "Straßencafé" ', f"in Zeile {line}."), ("szenen.json", 'é", ', 'é, ', "Schreibfehler"), ("szenen.json", None, "[1, 2,]", "Schreibfehler"),
                ("szenen.json", scene, new + new + scene, "„Mein Garten“ gibt es zweimal"), ("szenen.json", scene, new.replace("3:2", "5:2") + scene, "Format „5:2“"),
                ("szenen.json", None, text["charaktere.json"], "Aufbau"), ("szenen.json", None, "{}", "keine Szene"),
                ("charaktere.json", land, malta.replace("Südeuropa", "Mond") + land, "Aussehen „Mond“"), ("charaktere.json", land, malta.replace("Oliv", "Lila") + land, "„Lila“ gibt es bei Hautton nicht"),
                ("charaktere.json", '"Nase"', '"Nasen"', "„Nase“ fehlt"), ("charaktere.json", None, text["szenen.json"], "Aufbau")):
            found = load(name, text[name].replace(old, changed, 1) if old else changed, False)
            assert found.startswith("a.json: ") and said in found, (said, found)
        assert not [x for x in k.stored if "eigene-" in x]
        # Without one it is there at once, and stays
        load("szenen.json", "\ufeff" + text["szenen.json"].replace(scene, new + scene), True)
        load("charaktere.json", text["charaktere.json"].replace(land, malta + land), True)
        k.open()
        assert page.is_hidden("#dataHint") and page.evaluate("CATALOG['Mein Garten'].text") == "sitting in a garden" and page.evaluate("Object.keys(CATALOG).length") == 123
        page.click("#makerOpen")
        page.select_option("#maker-origin", "Malta")
        assert "Maltese" in k.text("#makerText") and k.value("#maker-skin") == "Oliv" and k.value("#maker-hair") == ""
        # One that no longer fits a later version: the page still works
        k.stored["/userdata/eigene-szenen.json"] = {"Porträt": [{"Titel": "x"}]}
        k.open()
        assert "eigene Liste für Szenen" in k.text("#dataHint") and page.evaluate("Object.keys(CATALOG).length") == 122
        page.click("#makerOpen")
        page.click("[data-list='charaktere.json'] summary")
        page.evaluate("window.before = true")
        button("charaktere.json", "Zurück zum Original").click()
        page.wait_for_function("!window.before && document.readyState === 'complete'")
        k.ready()
        assert "/userdata/eigene-charaktere.json" not in k.stored and page.evaluate("ORIGINS['Europäisch'].length") == 33
        assert not k.errors, k.errors


def test_listen_editor():
    """Entries are added, changed and deleted in a form, without touching a file."""
    with maindory() as k:
        page = k.page
        assert page.evaluate("[...document.querySelector('#format').options].map(x => x.value).filter(Boolean).sort().join()") == page.evaluate("[...SHAPES].sort().join()")
        page.click("#makerOpen")
        page.click("[data-list='charaktere.json'] summary")
        page.context.route("**/*", k.answer)
        page.context.route_web_socket("**/ws*", lambda ws: None)
        with page.expect_popup() as popup:
            page.click("[data-list='charaktere.json'] button:text-is('Editor öffnen')")
        editor = popup.value
        editor.set_default_timeout(8000)
        editor.on("pageerror", lambda e: k.errors.append(str(e)))
        own = lambda name="charaktere": k.stored.get(f"/userdata/eigene-{name}.json")

        def said(words):
            editor.wait_for_function("words => document.querySelector('#status').textContent.includes(words)", arg=words)

        def area(label):
            editor.select_option("#area", label=label)

        def entry(name):
            editor.locator("#entries button", has=editor.locator(f"span:text-is('{name}')")).click()

        def save():
            editor.click("#form .primary")
        editor.wait_for_selector("main:not([hidden])")
        # Swimwear: the examples are filled in, only the words have to be changed
        assert editor.locator("#area option:checked").text_content() == "Kleidung"
        editor.fill("#name", "Bademode")
        save()
        assert own() is None, "the empty fields are asked for"
        editor.check("[name=kind][value=bare]")
        editor.fill("#man1", "only red swim shorts, bare-chested and barefoot, ")
        assert "He wears only red swim shorts, bare-chested and barefoot, and stands" in editor.text_content("#preview")
        save()
        said("„Bademode“ ist gespeichert")
        assert own()["Merkmale"]["Kleidung"]["Bademode"] == ["", "rare", {"man": ["no shirt", "only red swim shorts, bare-chested and barefoot,"], "woman": ["a plain navy blue one-piece swimsuit", "only a plain navy blue one-piece swimsuit, barefoot,"]}]
        # mAIndory hears of it, and the text is complete
        k.wait_text("[data-list='charaktere.json'] [role=status]", "im Editor geändert")
        page.evaluate("window.before = true")
        page.click("[data-list='charaktere.json'] button:text-is('Änderungen übernehmen')")
        page.wait_for_function("!window.before && document.readyState === 'complete'")
        k.ready()
        page.select_option("#maker-sex", "Mann")
        page.select_option("#maker-dress", "Bademode")
        assert k.value("#maker-shot") == "Ganze Figur" and "He wears only red swim shorts, bare-chested and barefoot, and stands upright" in k.text("#makerText"), k.text("#makerText")
        for shot in ("Porträt", "Oberkörper"):
            page.select_option("#maker-shot", shot)
            assert "He wears no shirt and looks" in k.text("#makerText")
        # The rest in the front window, as clicks behind it take a second each
        editor.close()
        editor = page
        page.goto(f"{SITE}/extensions/mAIndory/editor.html")
        editor.wait_for_selector("main:not([hidden])")
        editor.evaluate("window.prompt = () => 'Garten'")
        # What is opened again is the same; originals keep their name and cannot be deleted
        kept = copy.deepcopy(own())
        for name in ("Bademode", "Unterwäsche", "Hemd, dunkle Hose"):
            entry(name)
            save()
            said(f"„{name}“ ist gespeichert")
            assert own() == kept, name
        assert not editor.is_editable("#name") and editor.is_hidden("#remove")
        same = """() => allAreas(data).flatMap(x => { area = x; return entriesOf(data, x).filter(([name, value]) => { showEntry(name); return JSON.stringify(formValue(value)) !== JSON.stringify(value); }).map(y => x.label + ': ' + y[0]); })"""
        assert editor.evaluate(same) == [], "saving without a change changes nothing"
        editor.evaluate("showAreas()")
        # A haircut with only its words works with every hair structure
        area("Frisur")
        editor.click("#new")
        editor.fill("#name", "Test")
        editor.fill("#words", "wild {hair}")
        save()
        said("„Test“ ist gespeichert")
        assert own()["Merkmale"]["Frisur"]["Test"] == "wild {hair}"
        # A country in a new group; a name exists only once; what is in use stays
        area("Haarfarbe")
        editor.click("#new")
        editor.fill("#name", "Grün")
        editor.fill("#words", "green")
        save()
        said("„Grün“ ist gespeichert")
        area("Neue Ländergruppe …")
        said("sobald du den ersten Eintrag")
        editor.fill("#name", "Albanien")
        editor.fill("#words", "Atlantean")
        editor.select_option("#typical-Haarfarbe", "Grün")
        save()
        said("gibt es schon")
        editor.fill("#name", "Atlantis")
        save()
        said("„Atlantis“ ist gespeichert")
        assert own()["Herkunft"]["Garten"] == {"Länder": [{"Name": "Atlantis", "Englisch": "Atlantean", "Aussehen": "Nordeuropa", "Haarfarbe": "Grün"}]}
        area("Haarfarbe")
        entry("Grün")
        editor.click("#remove")
        said("Das geht nicht: Atlantis: „Grün“ gibt es bei Haarfarbe nicht")
        assert "Grün" in own()["Merkmale"]["Haarfarbe"]
        area("Länder: Garten")
        entry("Atlantis")
        editor.click("#remove")
        said("„Atlantis“ ist gelöscht")
        assert "Garten" not in own()["Herkunft"]
        k.open()
        page.click("#makerOpen")
        page.select_option("#maker-curl", "Kraus")
        for _ in range(20):
            page.click("#makerRoll")
        assert "undefined" not in k.text("#makerText")
        page.goto(f"{SITE}/extensions/mAIndory/editor.html")
        editor.wait_for_selector("main:not([hidden])")
        # A file with incomplete clothes, written by hand: mAIndory refuses it, the editor helps to repair it
        for broken in ("swim shorts", ["", "swim shorts"], ["swim shorts", ""], ["swim shorts", "barefoot", "man"], ["", "rare", {"man": ["no shirt", "only swim shorts,"]}]):
            bad = copy.deepcopy(kept)
            bad["Merkmale"]["Kleidung"]["Bademode"] = broken
            assert "Bademode" in editor.evaluate("x => { try { readFeatures(x); return ''; } catch (err) { return err.message; } }", bad), broken
            editor.set_input_files("#file", {"name": "b.json", "mimeType": "application/json", "buffer": json.dumps(bad).encode()})
            said("Noch nicht gespeichert: Bei Kleidung fehlt für „Bademode“")
            entry("Bademode")
        assert "Bademode" in own()["Merkmale"]["Kleidung"] and own()["Merkmale"]["Frisur"]["Test"], "the stored list is still the old one"
        editor.fill("#woman1", "only a swimsuit, barefoot")
        editor.fill("#woman0", "a swimsuit")
        save()
        said("„Bademode“ ist gespeichert")
        assert own()["Merkmale"]["Kleidung"]["Bademode"][2]["woman"] == ["a swimsuit", "only a swimsuit, barefoot,"]
        editor.click("#original")
        editor.wait_for_selector("#original", state="hidden")
        assert own() is None
        # Scenes
        editor.click("nav a:text-is('Szenen')")
        editor.wait_for_function("document.querySelector('nav [aria-current]')?.textContent === 'Szenen' && !document.querySelector('main').hidden")
        assert editor.evaluate(same) == []
        editor.evaluate("showAreas()")
        area("Sport")
        entry("Laufen am Fluss")
        editor.click("#copy")
        editor.fill("#name", "Laufen am Meer")
        save()
        said("„Laufen am Meer“ ist gespeichert")
        first, last = own("szenen")["Sport"][0], own("szenen")["Sport"][-1]
        assert last == {**first, "Titel": "Laufen am Meer"}
        # The program is gone: nothing is lost here
        page.route("**/eigene-szenen.json*", lambda route: route.abort())
        editor.fill("#info", "neu")
        save()
        said("Nicht gespeichert")
        assert editor.input_value("#info") == "neu"
        page.unroute("**/eigene-szenen.json*")
        save()
        said("„Laufen am Meer“ ist gespeichert")
        assert own("szenen")["Sport"][-1]["Kurz"] == "neu"


def test_katalog():
    with maindory() as k:
        known = k.page.evaluate("Object.values(CATALOG)")
        shapes = k.page.evaluate("[...document.querySelector('#format').options].map(o => o.value)")
        assert len(known) == 122 and all(x["shape"] in shapes and x["shape"] and x["text"] and x["info"] for x in known), len(known)
        assert not [x["title"] for x in known if x["group"] != "In Gesellschaft" and re.search(r"\b(he|his|him|she|her|man|woman)\b", x["text"])], "for everybody"
        assert not [x["title"] for x in known if "full body" in x["text"] and not ("complete head" in x["text"] and re.search("look|smil|laugh|eyes on|expression", x["text"]))], "nobody without a head"
        k.page.click("#catalogOpen")
        k.page.wait_for_selector(".sceneRow")
        assert k.page.is_disabled("#catalogGo") and k.page.locator(".sceneRow").count() == 122
        k.page.fill("#catalogFind", "selfie")
        assert k.page.locator(".sceneRow").count() == 12 and k.page.locator("#catalogList section").count() == 1
        k.page.fill("#catalogFind", "")

        def tick(title):
            k.page.check(f".sceneRow:has(b:text-is('{title}')) input")
        tick("Kletterhalle")
        k.page.fill("#catalogFind", "strand joggen")
        assert k.page.locator(".sceneRow").count() == 1
        tick("Joggen am Strand")
        assert k.text("#catalogGo") == "2 Bilder erstellen"
        k.page.click("#catalogGo")
        assert "wer zu sehen" in k.text("#catalogInfo")
        k.page.fill("#catalogWho", "Mia")
        k.page.click("#catalogGo")
        k.page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        sizes = [(g["latent"]["inputs"]["width"], g["latent"]["inputs"]["height"]) for g in k.jobs]
        text = json.dumps(k.jobs[0])
        assert len(sizes) == 2 and 0.6 < sizes[0][0] / sizes[0][1] < 0.72 and sizes[1][0] / sizes[1][1] < 0.6, sizes
        assert "Mia, full body photo, the complete head" in text and "jogging along the beach" in text and "[2:3]" not in text
        # A scene of the user's own
        k.page.click("#catalogOpen")
        k.page.click("#catalogNone")
        k.page.click("#catalogNew")
        k.page.fill("#sceneName", "Auf dem Mond")
        k.page.fill("#sceneGroup", "Weltall")
        k.page.select_option("#sceneShape", "16:9")
        k.page.fill("#sceneText", "steht auf dem Mond,\nim Raumanzug")
        k.page.click("#sceneForm .primary")
        k.page.wait_for_selector("#sceneEdit", state="hidden")
        saved_scenes = k.stored["/userdata/scene-catalog.json"]
        assert [(x["group"], x["shape"], x["text"]) for x in saved_scenes.values()] == [("Weltall", "16:9", "steht auf dem Mond, im Raumanzug")]
        assert k.text("#catalogGo") == "1 Bild erstellen", "a new scene is ticked"
        asked = []
        k.page.once("dialog", lambda d: asked.append(d.message))
        k.page.click("#catalogUse")
        assert len(asked) == 1 and "geleert" in asked[0], "also when the scenes came from this window"
        assert k.value("#scenes") == "[16:9] steht auf dem Mond, im Raumanzug" and "eigenem Bildformat" in k.text("#scenesUsed")
        made = k.create()[0]["latent"]["inputs"]
        assert made["width"] > 1.7 * made["height"]
        # Changing a given one and getting it back
        k.open()
        k.page.click("#catalogOpen")
        k.page.wait_for_selector(".sceneRow")
        assert k.page.locator(".sceneRow").count() == 123
        k.page.click("[aria-label='„Barista“ ändern']")
        assert k.page.is_hidden("#sceneDelete")
        k.page.fill("#sceneName", "Kaffeebar")
        k.page.click("#sceneForm .primary")
        k.page.click("[aria-label='„Kaffeebar“ ändern']")
        assert k.text("#sceneDelete") == "Original wiederherstellen"
        k.page.click("#sceneDelete")
        k.page.wait_for_selector("[aria-label='„Barista“ ändern']")
        k.page.click("[aria-label='„Auf dem Mond“ ändern']")
        k.page.click("#sceneDelete")
        k.page.wait_for_function("document.querySelectorAll('.sceneRow').length === 122")
        assert k.stored["/userdata/scene-catalog.json"] == {}


def test_katalog_bild():
    with maindory() as k:
        own, = k.create("Ein Baum")

        def opened():
            k.page.click("#catalogOpen")
            k.page.wait_for_selector(".sceneRow")
            return k.value("#catalogWho")
        assert is_locked(k, png()) and opened() == "" and k.text("#catalogInfo") == "", "nothing for a photo"
        k.page.click("#catalogClose")
        assert not is_locked(k, png(graph=own))
        k.page.fill("#like", "2")
        assert opened().startswith("Exactly the same person as in the picture") and "ausgewählten Bild" in k.text("#catalogInfo")
        k.page.check(".sceneRow:has(b:text-is('Studio hell')) input")
        k.page.click("#catalogUse")
        assert k.value("#like") == "3"
        g, = k.create()
        text, size = json.dumps(g), next(x["inputs"] for x in g.values() if "Latent" in x["class_type"] and "width" in x["inputs"])
        assert "New picture: studio portrait photo" in text and "[3:4]" not in text and size["width"] < size["height"], size
        k.page.set_input_files("#photo", [])
        assert opened() == "", "gone with the picture"
        k.page.click("#catalogClose")


def test_loras_abwaehlen():
    """One click unticks all LoRAs, also while the list is folded, and does not unfold it."""
    with maindory() as k:
        assert k.page.is_hidden("#loraNone")
        rows = k.page.locator(".lora:not([hidden]) [type=checkbox]")
        for i in range(2):
            rows.nth(i).check()
        k.page.click("#loraFold > summary", position={"x": 20, "y": 8})
        k.page.click("#loraNone")
        assert k.page.locator(".lora :checked").count() == 0 and k.text("#loraCount") == "" and k.page.is_hidden("#loraNone")
        assert not k.page.evaluate("document.querySelector('#loraFold').open || document.querySelector('#compareBox').checkVisibility()")
        assert model_chain(k.create("Ein Ritter")[0]) == []


def test_charakter_lora_mit_bild():
    """A picture to edit asks about LoRAs of persons, and only about them."""
    with maindory() as k:
        page = k.page
        k.create("Ein Mann")
        name = list(k.pictures)[0]
        k.stored["/userdata/lora-tags.json"] = {"zweite.safetensors": ["Character"]}
        k.open()
        page.evaluate("window.confirm = text => { (window.asked ??= []).push(text); return window.answer; }")

        def choose(field, picture, answer):
            page.evaluate("x => { window.asked = []; window.answer = x; }", answer)
            page.click(f"#{field}Pick")
            page.click(f"#pickerList [aria-label='{picture}']")
        on = lambda: page.evaluate("chosenLoras().map(x => x.name)")
        tick(k, "stil.safetensors")
        tick(k, "zweite.safetensors")
        choose("pose", name, True)
        page.wait_for_selector("#poseShown", state="visible")
        assert not page.evaluate("asked.length") and len(on()) == 2, "only the pose is read, the LoRA gives the person"
        choose("photo", name, False)
        take(k, False)
        page.wait_for_function("asked.length === 1")
        assert "zweite" in page.evaluate("asked[0]") and "stil" not in page.evaluate("asked[0]") and len(on()) == 2
        choose("photo", name, True)
        take(k, False)
        page.wait_for_function("asked.length === 1")
        assert on() == ["stil.safetensors"]
        choose("photo", name, True)
        take(k, False)
        page.wait_for_timeout(300)
        assert not page.evaluate("asked.length"), "nothing left to ask"


def test_schnellsuche():
    """Every entry leads somewhere, only what is reachable is offered, and nothing gets started."""
    with maindory() as k:
        page = k.page
        titles = lambda: page.locator("#finderList span").all_text_contents()

        def find(text):
            if not page.is_visible("#finder"):
                page.keyboard.press("Control+k")
            page.fill("#finderText", text)
            return titles()
        focus = lambda: page.evaluate("document.activeElement.id || document.activeElement.parentElement.id")
        page.fill("#scene", "Ein Ritter")
        page.keyboard.press("Control+k")
        assert focus() == "finderText" and titles()[:4] == ["Prompt", "Modell", "Bildformat", "LoRAs"], titles()
        page.keyboard.press("Control+k")
        assert page.is_hidden("#finder") and focus() == "scene", "the same keys close it"
        page.click("#finderOpen")
        assert find("seed")[0] == "Genaue Werte"
        page.fill("#finderText", "gibtesnicht")
        page.keyboard.press("Enter")
        assert titles() == [] and "Nichts gefunden" in k.text("#finderInfo")
        page.fill("#finderText", "lora")
        assert titles()[0] == "LoRAs"
        page.keyboard.press("ArrowDown")
        second = page.locator("#finderList [aria-selected=true] span").text_content()
        assert second == titles()[1] != "LoRAs"
        page.keyboard.press("ArrowUp")
        page.keyboard.press("Enter")
        assert page.is_hidden("#finder") and focus() == "loraFold"

        # Folds open, tools and settings are found inside
        find("wildcards")
        page.keyboard.press("Enter")
        assert page.evaluate("document.querySelector('#randomFold').open") and focus() == "randomFold"
        find("selfie")
        page.keyboard.press("Enter")
        assert page.is_visible("#avatarStyle")
        find("falten")
        page.keyboard.press("Enter")
        assert page.is_visible("#faceStrength")
        find("laufwerk")
        page.click("#finderList [role=option]:has-text('Zweiter Ordner')")
        page.wait_for_function("document.activeElement.id === 'iniModelle'")
        page.keyboard.press("Control+k")
        assert page.is_hidden("#finder"), "not above another window"
        page.click("#settingsClose")

        # All of them, and no job comes from it
        jobs = len(k.jobs)
        for title in find(""):
            find(title)
            page.keyboard.press("Enter")
            page.wait_for_timeout(60)
            assert page.is_hidden("#finder"), title
            page.evaluate("document.querySelectorAll('dialog[open]').forEach(x => x.close())")
        assert len(k.jobs) == jobs
        assert not k.page.evaluate("GOALS.filter(x => !(x[1] === 'Tools' && x[3] in TOOLS || document.getElementById(x[3]))).map(x => x[0])")
        assert is_locked(k, png())
        assert not {"LoRAs", "Rechenweg", "Körperhaltung übernehmen"} & set(find("")) and "Stil" in titles()


def test_aehnlichkeit():
    """The slider sets how much the original counts, and what was saved as normal or strong still works."""
    with maindory() as k:
        page = k.page
        assert page.is_hidden("#like")
        page.set_input_files("#photo", file("foto.png", png(1024, 1024)))
        k.wait_text("#origin", "gesperrt")
        assert k.value("#like") == "2" and k.text("#likeInfo").startswith("Normal (2)") and "können sich ändern" in k.text("#likeInfo")
        seen = {}
        for value in ("1", "2", "2.25", "2.5", "3", "4"):
            page.fill("#like", value)
            g, = k.create("Eine rote Jacke")
            x = g["edit"]["inputs"]
            seen[value] = x["ref_boost"], x["ref_position"].split()[0], g["prompt"]["inputs"]["grounding_px"]
            assert page.evaluate("g => settingsOf(g).strong", g) == float(value)
        # 2 and 3 are what normal and strong used to be
        assert seen == {"1": (1, "beside", 512), "2": (2, "beside", 768), "2.25": (2.25, "beside", 832), "2.5": (2.5, "aligned", 896), "3": (3, "aligned", 1024), "4": (4, "aligned", 1024)}, seen
        assert "Sehr stark (4)" in page.evaluate("g => facts(g, settingsOf(g)).join()", g) and "bleiben nah" in k.text("#likeInfo")
        assert page.evaluate("[true, false, undefined, 2.5, 9, 'x'].map(likeOf)") == [3, 2, 2, 2.5, 4, 2]
        page.fill("#like", "2")
        page.check("#local")
        assert "bleiben nah" in k.text("#likeInfo"), "the part that stays is not moved"

        # Presets: an old one, and one with a value in between
        page.uncheck("#local")
        page.fill("#like", "2.75")
        page.evaluate("window.prompt = () => 'Neu'")
        page.click("#setupSave")
        k.wait_text("#setupInfo", "espeichert")
        saved = k.stored["/userdata/setups.json"]
        assert saved["Neu"]["strong"] == 2.75
        saved["Alt"] = {**saved["Neu"], "strong": True}
        k.stored["/userdata/setups.json"] = saved
        k.open()
        for name, value in (("Alt", "3"), ("Neu", "2.75")):
            page.select_option("#setup", name)
            page.wait_for_function("x => document.querySelector('#like').value === x", arg=value)


def test_krea_raw():
    """The undistilled Krea 2 gets its own steps, CFG and negative prompt, takes the LoRAs of Krea 2 and edits pictures with values of its own."""
    raw = "krea2_raw_int8_convrot.safetensors"
    nachbau.FAMILIES[raw] = "krea2"
    try:
        with maindory() as k:
            page = k.page
            turbo, = k.create("Ein Ritter")
            assert turbo["sample"]["inputs"]["cfg"] == 1
            page.select_option("#model", raw)
            assert (k.value("#steps"), k.value("#cfg")) == ("52", "3.5") and page.is_visible("#negbox") and page.is_visible("#photobox")
            assert page.is_disabled("#pose") and page.is_hidden("#variant") and page.is_hidden("#varyBox")
            tick(k, "stil.safetensors")
            page.evaluate("document.querySelector('#exact').open = true")
            page.fill("#negative", "Regen")
            g, = k.create("Ein Ritter")
            x = g["sample"]["inputs"]
            assert g["unet"]["inputs"]["unet_name"] == raw and g["clip"]["inputs"]["type"] == "krea2" and model_chain(g) == ["stil.safetensors"]
            assert (x["steps"], x["cfg"], x["positive"], x["negative"]) == (52, 3.5, ["prompt", 0], ["negative", 0]), x
            assert g["negative"]["inputs"]["text"] == "Regen" and page.evaluate("withoutWeights('(rot:1.2)')") == "rot"
            assert "ohne Wirkung" not in page.evaluate("g => facts(g, settingsOf(g)).join()", g)
            page.click("#browserOpen")
            assert page.locator("#browserLoras .card[data-name='stil.safetensors']").count() == 1
            page.click("#browserClose")
            page.select_option("#model", KREA)
            assert k.value("#steps") == "8" and page.evaluate("chosenLoras().length") == 1
            again, = k.create("Ein Ritter")
            assert again["sample"]["inputs"]["cfg"] == 1 and "negative" not in again

            # With a picture other values count, and the negative side sees it too
            values = lambda: (k.value("#steps"), k.value("#cfg"))
            page.select_option("#model", raw)
            page.fill("#negative", "")
            foto = {"name": "foto.png", "mimeType": "image/png", "buffer": png(90, 90)}
            page.set_input_files("#photo", foto)
            page.wait_for_selector("#origin:visible")
            assert values() == ("20", "3") and page.is_visible("#likebox") and page.is_hidden("#localBox") and k.value("#model") == raw
            g, = k.create("Entferne den Hut")
            x = g["sample"]["inputs"]
            assert (x["steps"], x["cfg"], x["model"], x["positive"], x["negative"]) == (20, 3, ["edit", 0], ["prompt", 0], ["negative", 0]), x
            assert g["unet"]["inputs"]["unet_name"] == raw and g["edit"]["inputs"]["model"] == ["lora", 0] and "identity_edit" in g["lora"]["inputs"]["lora_name"]
            assert g["negative"] == {**g["prompt"], "inputs": {**g["prompt"]["inputs"], "prompt": ""}}, g["negative"]
            assert page.evaluate("g => settingsOf({ ...g, negative: { ...g.negative, inputs: { ...g.negative.inputs, prompt: 'Regen' } } }).negative", g) == "Regen"
            page.set_input_files("#photo", [])
            assert values() == ("52", "3.5")
            page.fill("#steps", "30")
            page.set_input_files("#photo", foto)
            page.wait_for_selector("#origin:visible")
            assert values() == ("30", "3") # set by hand
            page.select_option("#model", KREA)
            assert k.value("#steps") == "8"
            page.select_option("#model", raw)
            assert values() == ("20", "3")
            # A picture Raw made from text does not bring its 52 steps along
            page.set_input_files("#photo", [])
            page.fill("#steps", "52")
            k.create("Ein Ritter")
            name = page.evaluate("ownPictures().then(x => x[0].name ?? x[0])")
            page.click("#photoPick")
            page.click(f"#pickerList [aria-label='{name}']")
            page.wait_for_selector("#taker[open]")
            assert page.locator("#takeRows [aria-label='Schritte'], #takeRows :text-is('Schritte'), #takeRows :text-is('CFG')").count() == 0 and page.locator("#takeRows :text-is('Rechenverfahren')").count() == 1
            page.click("#takeGo")
            page.wait_for_selector("#taker", state="hidden")
            assert values() == ("20", "3") and k.value("#model") == raw
            tool = page.evaluate("raw => faceGraph('x', { name: 'a.png', width: 512, height: 512 }, raw, null, '')", raw)
            assert (tool["sample"]["inputs"]["steps"], tool["sample"]["inputs"]["cfg"]) == (20, 3) and "general_edit" in tool["lora"]["inputs"]["lora_name"] and tool["negative"]["class_type"] == "Krea2EditGroundedEncode"
    finally:
        del nachbau.FAMILIES[raw]


def test_kurze_beschreibung():
    """A short text for a LoRA or model shows up under the mouse, in place of the file name."""
    with maindory() as k:
        page, lora = k.page, "stil.safetensors"
        row = page.locator(f".lora[data-name='{lora}']")
        page.wait_for_function("!document.querySelector('.lora label').title")
        row.locator(".tags button").last.click()
        page.wait_for_selector("#tagEditor[open]")
        assert lora in k.text("#fileInfo") and page.locator("#tagEditor").bounding_box()["width"] == 680
        page.fill("#aboutNew", "  Warme   Farben ")
        page.click("#aboutForm button")
        k.wait_text("#aboutInfo", "Gespeichert")
        assert k.stored["/userdata/lora-abouts.json"] == {lora: "Warme Farben"} and row.locator("label").get_attribute("title") == "Warme Farben"
        page.click("#tagClose")
        # "Fertig" saves, too, and models have a text of their own
        page.click("#modelName")
        assert k.value("#aboutNew") == "" and k.text("#aboutInfo") == ""
        page.fill("#aboutNew", "Für Porträts")
        page.click("#tagClose")
        page.wait_for_selector("#tagEditor", state="hidden")
        assert k.stored["/userdata/model-abouts.json"] == {KREA: "Für Porträts"}
        k.open()
        page.wait_for_function("document.querySelector('#model').selectedOptions[0].title === 'Für Porträts'")
        page.click("#browserOpen")
        name = lambda file: page.locator(f"#browser .card[data-name='{file}'] .name").get_attribute("title")
        assert [name(x) for x in (lora, KREA, FLUX)] == ["Warme Farben", "Für Porträts", FLUX]
        page.click("#browserClose")
        page.click("#makerOpen")
        assert page.locator(f"#makerTop .pickRow[data-name='{lora}'] label").get_attribute("title") == "Warme Farben"
        page.keyboard.press("Escape")
        # Emptied, it is gone
        row.locator(".tags button").last.click()
        assert k.value("#aboutNew") == "Warme Farben"
        page.fill("#aboutNew", "")
        page.click("#tagClose")
        page.wait_for_selector("#tagEditor", state="hidden")
        assert k.stored["/userdata/lora-abouts.json"] == {} and row.locator("label").get_attribute("title") == ""


def test_startmodell():
    """The model from the settings is there whenever the page is loaded and after a reset."""
    with maindory() as k:
        page = k.page
        model = lambda: k.value("#model")
        assert model() == KREA
        page.click("#settingsOpen")
        assert k.value("#startModel") == ""
        page.select_option("#startModel", FLUX)
        k.wait_text("#startModelInfo", "Gespeichert")
        page.click("#settingsClose")
        assert model() == KREA, "nothing changes under your hands"
        k.clear()
        assert (model(), k.value("#steps")) == (FLUX, "16")
        k.stored["/userdata/model-defaults.json"] = {FLUX: {"steps": "11"}}
        k.open()
        assert (model(), k.value("#steps")) == (FLUX, "11")
        g, = k.create("A tree")
        assert g["unet"]["inputs"]["unet_name"] == FLUX and g["sample"]["inputs"]["steps"] == 11
        page.reload()
        k.ready()
        assert model() == FLUX, "nobody touched it"
        for other in (KREA, REBUILT):
            page.select_option("#model", other)
            page.reload()
            k.ready()
            assert (model(), k.value("#steps")) == (FLUX, "11")
        # With a password the page comes by a reload, too
        k.shut = True
        page.reload()
        page.fill("#value", "geheim1")
        page.click("#go")
        k.ready()
        assert (model(), k.value("#steps")) == (FLUX, "11")
        # Private and out of sight: another one, and its name is not told
        k.stored["/userdata/private-folders.json"] = {"models": [FLUX], "hidden": True}
        k.open()
        assert model() == KREA
        page.click("#settingsOpen")
        assert k.value("#startModel") == FLUX and page.evaluate("document.querySelector('#startModel').selectedOptions[0].text") == "Privates Modell"
        page.keyboard.press("Alt+KeyP")
        page.wait_for_function("document.querySelector('#startModel').selectedOptions[0].text.includes('FLUX')")
        with page.expect_response("**/private-folders.json?overwrite=true"):  # saved last, or it would come after the next lines
            page.keyboard.press("Alt+KeyP")
        page.wait_for_function("document.querySelector('#startModel').selectedOptions[0].text === 'Privates Modell'")
        # Not installed any more, and back to the usual one
        k.stored["/userdata/private-folders.json"] = {}
        k.missing = (FLUX,)
        k.open()
        assert model() == KREA
        k.missing = ()
        k.open()
        assert model() == FLUX
        page.click("#settingsOpen")
        page.select_option("#startModel", "")
        k.wait_text("#startModelInfo", "Gespeichert")
        page.click("#settingsClose")
        k.open()
        assert model() == KREA and "startModel" not in str(k.stored)


def test_modelle_bewerten():
    """A mark per model, shown at the right edge of the list, that sorts it and can be filtered by in the overview."""
    with maindory() as k:
        page = k.page
        page.wait_for_selector("#modelMark:text('☆')")
        order = lambda: page.evaluate("[...document.querySelector('#model').options].map(o => [o.value, o.dataset.mark])")
        text = page.evaluate("document.querySelector('#model').selectedOptions[0].text")
        page.select_option("#model", FLUX)
        for _ in range(3): page.click("#modelMark") # quick clicks each count
        page.wait_for_selector("#modelMark:text('✕')")
        assert k.stored["/userdata/model-marks.json"] == {FLUX: "✕"} and order()[-1] == [FLUX, "✕"] and k.value("#model") == FLUX
        page.select_option("#model", KREA)
        assert page.inner_text("#modelMark") == "☆"
        page.click("#modelMark")
        page.wait_for_selector("#modelMark:text('★')")
        assert order()[0] == [KREA, "★"] and page.evaluate("document.querySelector('#model').selectedOptions[0].text") == text and "★ gut" in page.get_attribute("#modelMark", "title")
        official = page.evaluate("Object.fromEntries([...document.querySelector('#model').options].map(o => [o.value, o.dataset.official]))")
        assert official[KREA] == official[FLUX] == "✓" and official[REBUILT] == "", official
        # It survives a restart
        k.open()
        page.wait_for_selector("#modelMark:text('★')")
        assert order()[0] == [KREA, "★"] and order()[-1] == [FLUX, "✕"]

        page.click("#browserOpen")
        cards = lambda: page.evaluate("[...document.querySelectorAll('#browserModels .card')].map(x => x.dataset.name)")
        before = cards()
        page.click("#browserMarks button:text('✕ aussortieren (1)')")
        assert cards() == [FLUX]
        page.click("#browserModels .mark") # to none, the card stays until the filter is left
        page.wait_for_selector("#browserMarks button:text('✕ aussortieren (0)')")
        assert cards() == [FLUX] and k.stored["/userdata/model-marks.json"] == {KREA: "★"}
        page.click("#browserMarks button:text('✕')")
        assert cards() == before and page.locator("#browserMarks button").count() == 1
        mine = page.locator(f"#browserModels .card[data-name='{KREA}'] .mark")
        mine.click()
        page.wait_for_function("name => document.querySelector(`#browserModels .card[data-name='${name}'] .mark`).textContent === '?'", arg=KREA)
        assert cards() == before and k.value("#model") == KREA


def test_zeichen_in_listen():
    """Every list of models or LoRAs shows what is official and the own marks, also after one is changed."""
    with maindory() as k:
        page, style, second = k.page, "stil.safetensors", "zweite.safetensors"
        k.stored.update({"/userdata/model-marks.json": {KREA: "★", FLUX: "?"}, "/userdata/lora-marks.json": {style: "★", second: "✕"}, "/userdata/model-abouts.json": {FLUX: "Gut für Hände"}})
        k.open()
        k.create("A tree")
        def marks(where, *names):
            return page.evaluate("""([where, names]) => [...document.querySelectorAll(where)].map(list => {
                if (!list.matches(".marked")) throw new Error(where + " cannot show them");
                return names.map(name => { const o = [...list.options].find(o => o.value === name); return o && o.dataset.official + o.dataset.mark; }); })""", [where, names])
        page.click("#settingsOpen")
        assert marks("#startModel", KREA, FLUX, REBUILT) == [["✓★", "✓?", ""]]
        assert page.get_attribute(f"#startModel option[value='{FLUX}']", "title") == "Gut für Hände"
        page.click("#settingsClose")
        for opener, where, closer in ("#makerOpen", "#makerModel", "#makerClose"), ("#catalogOpen", "#catalogModel", "#catalogClose"):
            page.click(opener)
            page.wait_for_function("where => document.querySelector(where).options.length", arg=where)
            assert marks(where, KREA, FLUX) == [["✓★", "✓?"]], where
            # A long name ends with "…", so all fields of the row stay equally high
            high, cut, text = page.evaluate("""where => {
                const list = document.querySelector(where), other = [...list.options].find(o => !o.selected && !o.disabled), shown = list.querySelector("selectedcontent");
                other.textContent = "Ein sehr langer Name ".repeat(9);
                list.value = other.value;
                return [list.offsetHeight, shown.scrollWidth > shown.clientWidth, shown.textContent]; }""", where)
            assert high == 40 and cut and text.startswith("Ein sehr langer Name"), (where, high, cut, text)
            page.click(closer)
        assert page.locator("#faceModel, #byModel, #byLora, .paneFilter .marked").count() == page.locator(":is(#faceModel, #byModel, #byLora, .paneFilter .marked) > button > selectedcontent").count() == 7
        assert marks("#faceModel", KREA) == [["✓★"]] and marks("#pairOne, #pairTwo", style, second) == [["★", "✕"]] * 2
        page.evaluate("setLora(loraRow('stil.safetensors'), true, 1)")
        page.wait_for_function("document.querySelector('#compare').options.length === 2")
        assert marks("#compare", style) == [["★"]]
        k.create("A tree")
        k.gallery()
        page.wait_for_function("document.querySelector('#byLora').options.length === 2")
        assert marks("#byModel", KREA) == [["✓★"]] and marks("#byLora", style) == [["★"]]
        page.click("#explorerOpen")
        page.wait_for_function("[...document.querySelectorAll('.paneFilter .byLora')].every(x => x.options.length === 2)")
        assert marks(".paneFilter .byModel", KREA) == [["✓★"]] * 2 and marks(".paneFilter .byLora", style) == [["★"]] * 2
        page.click("#explorerClose")
        # A new mark reaches the lists at once
        page.evaluate("changeMark('stil.safetensors', false)")
        page.wait_for_function("document.querySelector('#byLora').options[1].dataset.mark === '?'")
        assert marks("#pairOne, #compare, #byLora", style) == [["?"]] * 3
        page.evaluate("name => changeMark(name, true)", KREA)
        page.wait_for_function("document.querySelector('#byModel').options[1].dataset.mark === '?'")


def test_loras_bewerten():
    """LoRAs have the same marks. Nothing moves while clicking, the order follows later."""
    with maindory() as k:
        page, first, second = k.page, "stil.safetensors", "zweite.safetensors"
        order = lambda: page.evaluate("loraRows().map(x => x.dataset.name).filter(x => x === 'stil.safetensors' || x === 'zweite.safetensors')")
        sign = lambda name, mark, where=".lora": page.wait_for_function("([where, name, mark]) => document.querySelector(`${where}[data-name='${name}'] .mark`).textContent === mark", arg=[where, name, mark])
        sign(first, "☆")
        button = page.locator(f".lora[data-name='{first}'] .mark")
        for _ in range(3): button.click()
        sign(first, "✕")
        page.locator(f".lora[data-name='{second}'] .mark").click()
        sign(second, "★")
        assert k.stored["/userdata/lora-marks.json"] == {first: "✕", second: "★"} and order() == [first, second] and "/userdata/model-marks.json" not in k.stored
        k.open()
        sign(first, "✕")
        assert order() == [second, first]

        page.click("#browserOpen")
        cards = lambda: page.evaluate("[...document.querySelectorAll('#browserLoras .card')].map(x => x.dataset.name)")
        assert cards() == [second, first] and page.is_hidden("#browserMarks")
        page.click("#browserLoraMarks button:text('✕ aussortieren (1)')")
        assert cards() == [first]
        page.click("#browserLoras .mark")
        sign(first, "☆", "#browserLoras .card")
        assert cards() == [first] and k.stored["/userdata/lora-marks.json"] == {second: "★"}
        page.locator("#browserLoras .mark").click()
        sign(first, "★", "#browserLoras .card")
        page.click("#browserLoraMarks button:text('✕')")
        assert cards() == [second, first]
        page.click("#browserClose")
        page.wait_for_function("loraRows()[0].dataset.name === 'stil.safetensors'")
        sign(first, "★")
        page.click("#makerOpen")
        assert page.locator(f"#makerTop .pickRow[data-name='{first}'] .rated").get_attribute("data-mark") == "★"


def test_formular_bild_waehlen():
    """The fields of the form take own pictures too, with the same locks as for files from the disk."""
    with maindory() as k:
        page = k.page
        k.create("Ein Mann")
        name = list(k.pictures)[0]
        k.pictures["foto.png"] = png(90, 90)
        k.open()

        def pick(field, picture):
            page.click(f"#{field}Pick")
            page.click(f"#pickerList [aria-label='{picture}']")
        chosen = lambda field: page.evaluate("x => document.getElementById(x).files[0]?.name", field)
        pick("pose", "foto.png")
        page.wait_for_selector("#poseShown", state="visible")
        assert "SDPoseDrawKeypoints" in kinds(k.create("Ein Ritter")[0])
        pick("photo", "foto.png")
        k.wait_text("#origin", "gesperrt")
        assert page.is_hidden("#lorabox") and page.is_disabled("#posePick") and page.is_disabled("#secondPick")
        pick("photo", name)
        take(k, False)
        page.wait_for_selector("#secondPick:enabled")
        assert chosen("photo") == name and page.is_visible("#lorabox")
        pick("second", "foto.png")
        k.wait_text("#pickerInfo", "echte Person")
        assert not chosen("second")
        page.click(f"#pickerList [aria-label='{name}']")
        page.wait_for_selector("#secondShown", state="visible")
        page.click("#photoPick")
        page.click("#pickerClose")
        assert chosen("photo") == name, "closing changes nothing"


def test_katalog_bild_waehlen():
    """The picture of a figure is chosen in the window of the scenes; a photo is refused."""
    with maindory() as k:
        page = k.page
        k.create("Ein Mann")
        name = list(k.pictures)[0]
        k.pictures["foto.png"] = png(90, 90)
        k.stored["/userdata/picture-trash.json"] = {"weg.png": True}
        k.pictures["weg.png"] = k.pictures[name]
        k.open()  # "Meine Bilder" was not open yet
        page.select_option("#model", ZIMAGE)  # cannot edit pictures
        page.click("#catalogOpen")
        page.wait_for_selector(".sceneRow")
        assert page.is_hidden("#catalogShown") and page.is_hidden("#catalogDrop")
        page.fill("#catalogFind", "studio hell")
        page.fill("#catalogWho", "Mia")
        page.click("#catalogPick")
        page.click("#pickerList [aria-label='foto.png']")
        assert page.locator("#pickerList button").count() == 2, "nothing from the bin"
        k.wait_text("#pickerInfo", "echte Person")
        page.click("#pickerClose")
        assert page.evaluate("document.querySelector('#photo').files.length") == 0 and k.value("#catalogWho") == "Mia"
        page.click("#catalogPick")
        page.click(f"#pickerList [aria-label='{name}']")
        page.wait_for_selector("#catalogShown:not([hidden])")
        assert k.value("#catalogWho").startswith("Exactly the same person as in the picture") and k.value("#catalogModel") == k.value("#model") != ZIMAGE
        assert "ausgewählten Bild" in k.text("#catalogInfo") and "keine Bilder bearbeiten" in k.text("#catalogInfo") and k.text("#catalogPick") == "Ändern"
        # Ticking a LoRA leaves the search alone
        page.click("#catalog .pick summary")
        page.check("#catalog .pickRow[data-name='stil.safetensors'] [type=checkbox]")
        page.uncheck("#catalog .pickRow[data-name='stil.safetensors'] [type=checkbox]")
        assert k.value("#catalogFind") == "studio hell"
        page.click("#catalogTitle")
        page.check(".sceneRow:has(b:text-is('Studio hell')) input")
        before = len(k.jobs)
        page.click("#catalogGo")
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        text = json.dumps(k.jobs[-1])
        assert len(k.jobs) == before + 1 and "New picture: studio portrait photo" in text and "LoadImage" in kinds(k.jobs[-1])
        page.click("#catalogOpen")
        page.click("#catalogDrop")
        page.wait_for_selector("#catalogShown", state="hidden")
        assert k.value("#catalogWho") == "" and page.evaluate("document.querySelector('#photo').files.length") == 0


def test_baukasten():
    with maindory() as k:
        page = k.page
        page.evaluate("loraWords.all['stil.safetensors'] = 'mia'")
        tick(k, "stil.safetensors")

        def drawn(count=400):
            return page.evaluate("n => Array.from({ length: n / 50 }, () => drawPeople(50)).flat()", count)

        def pick(**values):
            for name, value in values.items():
                page.select_option("#maker-" + name, value)
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        assert "Das Gesicht kommt von „stil“" in k.text("#makerInfo") and k.text("#makerGo") == "6 Charaktere erstellen"
        # Everything by chance: complete sentences, nothing that does not go together
        for x in drawn():
            text, note = x["text"], x["note"]
            words, age = len(text.replace("{extra} ", "").split()), int(re.search(r"(\d+)-year-old", text)[1])
            assert not re.search(r"undefined|null|false|\{(?!extra\})|  |\.\.", text + note) and 90 <= words <= 152, (words, text)
            assert 20 <= age <= 69 and (age < 60 or re.search("salt-and-pepper|gray|white|bald", text.split("She has" if "Frau" in note else "He has")[1])), text
            assert ("Frau" in note) == (" woman " in text) == ("She wears" in text and not re.search("beard|goatee|mustache|clean-shaven face", text)), text
            assert "Japan" not in note and "Nigeria" not in note or re.search("dark brown|black|gray|salt|white", text.split(" has ")[1]), text
        assert len({x["text"] for x in drawn(50)}) == 50
        # What is chosen counts in every picture
        pick(sex="Mann", beard="Kein Bart")
        assert all("completely clean-shaven face" in x["text"] and not re.search("full beard|stubble|goatee|mustache", x["text"]) for x in drawn(100))
        pick(sex="Frau", origin="Afrikanisch", hair="Rot", cut="Bob", height="Groß")
        assert k.value("#maker-shot") == "Ganze Figur" and "Ganze Figur" in k.text("#makerInfo"), "a portrait does not show the height"
        assert page.is_disabled("#maker-beard") and "Glatze" in k.text("#maker-cut") and "Raspelkurz" not in k.text("#maker-cut")
        page.fill("#maker-age", "80")
        page.check("#makerMarks label:has-text('Brille') input")
        people = drawn(50)
        assert all("photo from head to feet of an 80-year-old" in x["text"] and "bob of" in x["text"] and "copper red" in x["text"] and "tall with long legs" in x["text"] and "glasses" in x["text"] and "both shoes" in x["text"] for x in people), people[0]
        assert {x["note"].split(" · ")[2] for x in people} == {"Nigeria", "Senegal", "Kenia", "Äthiopien", "Afroamerikanisch"}
        # Adults only
        page.fill("#maker-age", "17")
        page.click("#makerGo")
        assert page.is_visible("#maker") and not k.jobs
        page.fill("#maker-age", "33")
        page.fill("#makerExtra", "eine silberne Halskette")
        page.fill("#makerCount", "3")
        first = k.text("#makerText")
        assert "Also visible: eine silberne Halskette. She wears" in first
        page.click("#makerGo")
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert len(k.jobs) == 3 and k.jobs[0]["prompt"]["inputs"]["text"] == first
        assert len({g["prompt"]["inputs"]["text"] for g in k.jobs}) == 3 == len({g["sample"]["inputs"]["seed"] for g in k.jobs})
        assert all("stil.safetensors" in model_chain(g) for g in k.jobs), "the ticked person counts"
        size = k.jobs[0]["latent"]["inputs"]
        assert size["width"] < 0.72 * size["height"] and "Frau · 33 Jahre" in k.text("#caption") and k.value("#scene") == ""
        page.click("#again")
        page.wait_for_function("!working && document.querySelectorAll('#variants button').length === 4")
        assert k.jobs[3]["prompt"]["inputs"]["text"] in [g["prompt"]["inputs"]["text"] for g in k.jobs[:3]] and k.jobs[3]["sample"]["inputs"]["seed"] not in [g["sample"]["inputs"]["seed"] for g in k.jobs[:3]]
        # The choice is still there after a reload, the text can be taken over
        k.open()
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        assert (k.value("#maker-cut"), k.value("#maker-age"), k.value("#makerCount")) == ("Bob", "33", "3")
        page.fill("#makerCount", "10")
        page.click("#makerGo")
        page.wait_for_function("!working && document.querySelectorAll('#variants button').length === 10")
        assert page.is_hidden("#trainMade"), "ten different persons are no training"
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        text = k.text("#makerText")
        page.click("#makerUse")
        assert k.value("#scene") == text and k.value("#format") == "2:3" and page.is_hidden("#maker")
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        page.click("#makerReset")
        assert k.value("#maker-cut") == "" and k.value("#maker-shot") == "Porträt" and not page.is_checked("#makerMarks input >> nth=4")
        # Plain underwear, for whom it fits, and never by chance
        pick(dress="")
        assert not any("briefs" in x["text"] or "no shirt" in x["text"] for x in drawn())
        pick(dress="Unterwäsche")
        assert k.value("#maker-shot") == "Ganze Figur"
        for x in drawn(100):
            assert ("bra and matching briefs" in x["text"]) == ("Frau" in x["note"]) != ("boxer briefs" in x["text"]) and "both bare feet" in x["text"] and "shoes" not in x["text"], x["text"]
        # Saved with a name, together with the model
        pick(sex="Mann", beard="Kein Bart")
        page.fill("#makerExtra", "eine Kette")
        page.fill("#makerCount", "4")
        page.select_option("#makerModel", REBUILT)
        assert k.value("#model") == REBUILT
        page.evaluate("prompt = () => ' Held  1 '")
        page.click("#makerSave")
        k.wait_text("#makerInfo", "gespeichert")
        kept = k.stored["/userdata/characters.json"]["Held 1"]
        assert (kept["model"], kept["beard"], kept["dress"], kept["extra"], kept["count"]) == (REBUILT, "Kein Bart", "Unterwäsche", "eine Kette", "4")
        page.click("#makerReset")
        page.select_option("#makerModel", KREA)
        k.open()
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        page.select_option("#makerSaved", "Held 1")
        assert (k.value("#maker-sex"), k.value("#maker-beard"), k.value("#maker-dress"), k.value("#makerExtra"), k.value("#makerCount"), k.value("#model")) == ("Mann", "Kein Bart", "Unterwäsche", "eine Kette", "4", REBUILT)
        assert "boxer briefs" in k.text("#makerText") and "4 Charaktere" in k.text("#makerGo")
        page.click("#makerDelete")
        k.wait_text("#makerInfo", "Gelöscht")
        assert k.stored["/userdata/characters.json"] == {} and k.value("#maker-sex") == "Mann"


def test_bedienung():
    """The way from the finished picture on, nothing gets lost unasked, and errors people can read."""
    with maindory() as k:
        page = k.page
        assert page.get_attribute("#jump [aria-current]", "data-to") == "scene"
        # An empty prompt is explained, and nothing of it stays once it is filled
        page.click("#go")
        assert "was auf dem Bild" in page.evaluate("$('scene').validationMessage") and not k.jobs
        page.evaluate("$('scene').value = 'Ein Baum'; $('go').onclick()")
        assert page.evaluate("$('scene').checkValidity()")
        # The order of a refined prompt; an instruction for a photo has none
        assert page.evaluate("[writer('Baum', false, false), writer('Baum', false, true), writer('Baum', true, false), writer('Baum', false, false, 'Wald')].map(g => g.write.inputs.prompt.includes('Reihenfolge'))") == [True, False, False, False]
        # Reset asks as soon as something would be lost
        page.fill("#scene", "Ein Baum am See")
        page.evaluate("() => { window.asked = 0; window.confirm = () => { asked++; return false; }; }")
        page.click("#clear")
        assert k.value("#scene") == "Ein Baum am See" and page.evaluate("asked") == 1
        # A preview is not kept, a picture opens in "Meine Bilder"
        page.click("#tryout")
        k.wait_text("#status", "Fertig")
        assert page.is_hidden("#openResult") and "Meine Bilder" not in k.text("#status")
        k.create()
        assert "liegt in „Meine Bilder“" in k.text("#status")
        page.click("#openResult")
        page.wait_for_selector("#reuseBox:not([hidden])")
        assert page.evaluate("pictures[current]") == list(k.pictures)[-1] and page.evaluate("$('gallery').open")
        page.click("#close")
        # With "Meine Bilder" already open the new one is there at once too
        k.create("Ein Haus im Wald")
        page.click("#openResult")
        page.wait_for_selector("#reuseBox:not([hidden])")
        assert page.evaluate("pictures[current]") == list(k.pictures)[-1] and len(k.pictures) == 2
        # Into the bin and back
        page.click("#trashShown")
        page.wait_for_selector("#viewer #undoInfo:not([hidden])")
        page.click("#undoGo")
        page.wait_for_function("!Object.keys(trash.all).length && $('undoInfo').hidden")
        page.click("#close")
        page.wait_for_function("$('thumbs').querySelector('img').alt.startsWith('Ein Haus im Wald, ')")
        page.click("#thumbs .bin >> nth=0")
        page.wait_for_selector("body > #undoInfo:not([hidden])")
        page.keyboard.press("Control+z")
        page.wait_for_function("!Object.keys(trash.all).length && $('undoInfo').hidden")
        # Filters are folded, but say that they are on
        page.select_option("#byModel", index=1)
        page.click("#filterMore")
        assert page.is_hidden("#byModel") and k.text("#filterMore") == "Filter (1)"
        page.click("#filterClear")
        assert k.value("#byModel") == "" and page.is_hidden("#filterClear")
        # Settings that were changed are not dropped unasked, neither by the button nor by Esc
        page.click("#settingsOpen")
        page.wait_for_function("$('iniBilder').value && iniBefore === iniNow()")
        page.fill("#iniArchiv", "X:\\Neu")
        page.click("#settingsClose")
        page.keyboard.press("Escape")
        assert page.is_visible("#settings") and page.evaluate("asked") == 3
        page.evaluate("window.confirm = () => true")
        page.click("#settingsClose")
        assert page.is_hidden("#settings")
        # A word explained inside a window, then again on the page
        page.click("#settingsOpen")
        page.click("label[for=iniBranch] + .explain")
        assert page.is_visible("#settings #hints") and "dev" in k.text("#hintsWhat")
        page.click("#hints button")
        page.click("#settingsClose")
        page.evaluate("$('exact').open = true")
        page.click("#samplerHint")
        assert page.is_visible("#hints") and page.is_visible("#hintsTip")
        page.click("#hints button")
        # What nobody can read only stands behind the symbol, what the program says itself stays
        assert page.evaluate("plainError('Das Passwort stimmt nicht.')") == "Das Passwort stimmt nicht."
        page.evaluate("$('status').textContent = plainError('TypeError: xyz')")
        page.click("#status .explain")
        assert "TypeError" not in k.text("#status") and k.text("#hintsWhat") == "TypeError: xyz"
        page.click("#hints button")
        # On a phone the progress comes into view
        page.set_viewport_size({"width": 390, "height": 800})
        page.evaluate("scrollTo({ top: 0, behavior: 'instant' })")
        page.click("#go")
        page.wait_for_function("() => { const r = $('status').getBoundingClientRect(); return r.top > 90 && r.bottom < innerHeight; }")
        page.wait_for_function("!working")
        assert not k.errors, k.errors


def test_kopfleiste():
    with maindory() as k:
        page = k.page
        assert page.eval_on_selector_all("#jump button", "all => all.map(x => x.textContent)")[-7:] == ["Tools", "Meine Bilder", "Explorer", "Szenenkatalog", "Charaktere", "Karten", "Chat"]
        for key, window in (("Digit7", "catalog"), ("Digit8", "maker"), ("e", "explorer")):
            page.keyboard.press(f"Alt+{key}")
            page.wait_for_selector(f"#{window}[open]")
            page.click(f"#{window}Close")
        page.wait_for_function("!document.querySelector('#gallery').open")  # the explorer closes it a moment later
        for key in ("Digit6",):
            page.keyboard.press(f"Alt+{key}")
        assert not page.evaluate("document.querySelector('#gallery').open || document.querySelector('#explorer').open"), "letters instead"
        page.keyboard.press("Alt+m")
        assert page.evaluate("document.querySelector('#gallery').open"), "the others still jump"
        # Started far down, the new picture comes into view
        page.set_viewport_size({"width": 1300, "height": 700})
        page.evaluate("() => { document.body.style.minHeight = '4000px'; scrollTo({ top: 3000, behavior: 'instant' }); }")
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        page.fill("#makerCount", "1")
        page.click("#makerGo")
        page.wait_for_function("() => { const r = document.querySelector('#view').getBoundingClientRect(); return r.bottom > 200 && r.top < innerHeight - 200; }")
        page.wait_for_function("!working")
        for width in (1300, 390):
            page.set_viewport_size({"width": width, "height": 800})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert not k.errors, k.errors


def test_herkunft():
    with maindory() as k:
        page = k.page
        # Every origin has typical features, and only ones that exist
        assert page.evaluate("""() => { const known = Object.entries(ORIGINS).flatMap(([group, all]) => [...group === 'Weitere' ? [] : [group], ...all.map(x => x[0])]);
            return known.filter(x => !TYPICAL[x]).concat(Object.keys(TYPICAL).filter(x => !known.includes(x)), Object.values(TYPICAL).flatMap(all => all.filter((x, i) => x && !MAKER_FIELDS[TYPICAL_FIELDS[i]][1].some(y => y[0] === x)))); }""") == []
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")

        def pick(name, value):
            page.fill("#maker-age", value) if name == "age" else page.select_option("#maker-" + name, value)

        def now(*names):
            return [k.value("#maker-" + x) for x in names]
        look = "skin", "hair", "curl", "eyes", "lids"
        pick("origin", "Finnland")
        assert now(*look) == ["Sehr hell", "Blond", "Glatt", "Blau", ""] and "Haarfarbe blond" in k.text("#makerInfo")
        assert "Finnish" in k.text("#makerText") and "golden blond" in k.text("#makerText")
        pick("origin", "Rumänien")
        assert now(*look) == ["Hell", "Dunkelbraun", "Glatt", "Braun", ""] and "Romanian" in k.text("#makerText")
        pick("origin", "USA")
        assert now(*look) == ["Hell", "", "", "", ""] and "-year-old American " in k.text("#makerText")
        pick("origin", "Nordamerikanisch")
        assert now(*look) == [""] * 5
        pick("origin", "Asiatisch")
        assert now(*look) == ["", "Schwarz", "Glatt", "Dunkelbraun", "Mandelförmig"]
        # Chosen by hand it stays, until it is given free again; what was filled in looks different, also after opening it again
        def filled():
            return page.eval_on_selector_all("#maker .filled", "all => all.map(x => x.id.slice(6))")
        assert filled() == ["hair", "curl", "eyes", "lids"]
        pick("hair", "Rosa")
        assert filled() == ["curl", "eyes", "lids"]
        k.open()
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        assert filled() == ["curl", "eyes", "lids"] and now("hair") == ["Rosa"]
        pick("origin", "Italien")
        assert filled() == ["skin", "curl", "eyes"]
        assert now("hair", "eyes", "lids") == ["Rosa", "Braun", ""] and "eigene Wahl bleibt: Haarfarbe rosa" in k.text("#makerInfo")
        pick("hair", "")
        pick("origin", "Japan")
        assert now("hair") == ["Schwarz"]
        # Age and hair
        pick("age", "66")
        assert now("hair") == ["Grau"]
        pick("origin", "Finnland")
        assert now("hair", "eyes") == ["Grau", "Blau"]
        pick("age", "80")
        assert now("hair") == ["Grau"]
        pick("age", "30")
        assert now("hair") == ["Blond"]
        # Haircut, face and sex
        pick("sex", "Frau")
        pick("cut", "Großer Afro")
        assert now("curl") == ["Kraus"]
        # Curls and structure belong together, the last choice counts
        pick("curl", "Glatt")
        assert now("cut") == [""]
        pick("cut", "Lange Locken")
        assert now("curl") == ["Lockig"] and "curly" in k.text("#makerText") and "bouncy curls" in k.text("#makerText")
        pick("origin", "Japan")
        assert now("cut", "curl", "hair") == ["Lange Locken", "Lockig", "Schwarz"]
        pick("curl", "")
        assert page.evaluate("drawPeople(50).every(x => x.chosen.curl === 'Lockig')")
        page.click("#makerReset")
        pick("sex", "Mann")
        pick("beard", "Kinnbart")
        pick("sex", "Frau")
        assert now("beard", "hair") == ["", ""]
        # The person of a picture gets a new origin: nothing there was chosen by hand
        page.evaluate("openMaker({ sex: 'Mann', age: '28', origin: 'Kuba', skin: 'Oliv', hair: 'Rot', curl: 'Lockig', cut: 'Seitenscheitel', face: 'Rund', chin: 'Weich, rund', nose: 'Breit' }, '5')")
        k.wait_text("#makerText", "Cuban")
        pick("age", "31")
        assert now("hair", "cut") == ["Rot", "Seitenscheitel"], "a few years change nothing"
        pick("origin", "Nigeria")
        assert now("skin", "hair", "curl", "cut", "nose") == ["Dunkelbraun", "Schwarz", "Kraus", "", "Breit"]
        pick("face", "Eckig")
        assert now("chin") == [""]
        assert not k.errors, k.errors


def test_tag_filter():
    """One of the chosen tags is enough, for LoRAs and models; the search narrows it down."""
    with maindory() as k:
        page = k.page
        k.stored["/userdata/lora-tags.json"] = {"stil.safetensors": ["Malerei", "Alt"], "zweite.safetensors": ["Figur"]}
        k.stored["/userdata/model-tags.json"] = {KREA: ["Foto"], FLUX: ["Schnell", "Foto"], ZIMAGE: ["Klein"]}
        k.open()
        page.wait_for_selector("#tagFilter button")

        def loras():
            return page.evaluate("loraRows().filter(x => !x.hidden && !x.classList.contains('filtered')).map(x => x.dataset.name)")

        def models():
            return set(page.evaluate("[...document.querySelector('#model').options].filter(x => !x.hidden).map(x => x.value)"))
        everything = models()
        assert len(loras()) == 2
        page.click("#tagFilter [data-tag=Figur]")
        assert loras() == ["zweite.safetensors"]
        page.click("#tagFilter [data-tag=Malerei]")
        assert loras() == ["stil.safetensors", "zweite.safetensors"] and k.text("#filterInfo").startswith("2 von 2")
        page.fill("#loraText", "stil")
        assert loras() == ["stil.safetensors"]
        page.fill("#loraText", "")
        page.click("#tagFilter [data-tag=Figur]")
        assert loras() == ["stil.safetensors"]
        page.click("#tagFilter [data-tag=Malerei]")
        assert len(loras()) == 2 and page.is_hidden("#filterInfo")
        # The same in the windows, each with a filter of its own; what is ticked stays
        for window in ("maker", "catalog"):
            page.click(f"#{window}Open")
            page.click(f"#{window} .pick summary")

            def shown():
                return sorted(x.get_attribute("data-name") for x in page.query_selector_all(f"#{window} .pickRow") if x.is_visible())
            assert len(shown()) == 2 and page.locator(f"#{window} .pickTags button").count() == 3
            page.click(f"#{window} [data-tag=Figur]")
            assert shown() == ["zweite.safetensors"]
            page.click(f"#{window} [data-tag=Alt]")
            assert len(shown()) == 2
            page.click(f"#{window} [data-tag=Figur]")
            assert shown() == ["stil.safetensors"]
            page.check(f"#{window} .pickRow[data-name='stil.safetensors'] [type=checkbox]")
            page.click(f"#{window} [data-tag=Alt]")
            page.click(f"#{window} [data-tag=Figur]")
            assert len(shown()) == 2, "the ticked one"
            page.uncheck(f"#{window} .pickRow[data-name='stil.safetensors'] [type=checkbox]")
            page.click(f"#{window}Close")
            assert len(loras()) == 2, "the form is not filtered"
        # And in the overview
        page.click("#browserOpen")
        page.click("#browserTags [data-tag=Figur]")
        assert page.eval_on_selector_all("#browserLoras .card", "all => all.map(x => x.dataset.name)") == ["zweite.safetensors"]
        page.click(f"#browserModels .card[data-name='{SDXL}'] .cover")
        assert page.is_hidden("#browserTags") and page.locator("#browserLoras .card").count() == 1, "no tag left to filter by"
        page.click(f"#browserModels .card[data-name='{KREA}'] .cover")
        page.click("#browserClose")
        page.click("#modelFilter [data-tag=Klein]")
        assert models() == {ZIMAGE}
        page.click("#modelFilter [data-tag=Schnell]")
        assert models() == {ZIMAGE, FLUX}
        page.click("#modelFilter [data-tag=Klein]")
        page.click("#modelFilter [data-tag=Schnell]")
        assert models() == everything


def test_loras_im_fenster():
    """Model and LoRAs can be chosen in both windows and are the same as in the form."""
    with maindory() as k:
        page = k.page
        page.evaluate("loraWords.all['zweite.safetensors'] = 'mia'")

        def pick(window, name):
            return page.locator(f"#{window} .pickRow", has=page.locator(f"label:has-text('{name}')"))

        def summary(window):
            return k.text(f"#{window} .pick summary")
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        assert summary("maker") == "Keine ausgewählt"
        page.click("#maker .pick summary")
        # The person of a LoRA can be ticked too, is kept with the character and comes back
        pick("maker", "zweite").locator("[type=checkbox]").check()
        assert summary("maker") == "zweite (1)" and "Das Gesicht kommt von „zweite“" in k.text("#makerInfo")
        page.evaluate("prompt = () => 'Mit Person'")
        page.click("#makerSave")
        k.wait_text("#makerInfo", "gespeichert")
        assert k.stored["/userdata/characters.json"]["Mit Person"]["loras"] == [{"name": "zweite.safetensors", "strength": 1}]
        page.click("#maker .pick summary")
        pick("maker", "zweite").locator("[type=checkbox]").uncheck()
        assert summary("maker") == "Keine ausgewählt" and k.text("#makerInfo") == ""
        page.select_option("#makerSaved", "")
        page.select_option("#makerSaved", "Mit Person")
        assert summary("maker") == "zweite (1)" and "Das Gesicht kommt von „zweite“" in k.text("#makerInfo")
        assert page.is_visible("#maker .pickRow")
        pick("maker", "zweite").locator("[type=checkbox]").uncheck()
        assert pick("maker", "alt").count() == 0, "another model"
        pick("maker", "stil").locator("[type=checkbox]").check()
        pick("maker", "stil").locator("[type=number]").fill("0.7")
        pick("maker", "stil").locator("[type=number]").press("Tab")
        assert summary("maker") == "stil (0,7)" and page.evaluate("chosenLoras()") == [{"name": "stil.safetensors", "strength": 0.7}]
        pick("maker", "stil").locator("[type=number]").fill("9")
        page.keyboard.press("Tab")
        assert summary("maker") == "stil (0,7)", "too strong"
        # Escape closes the list first, a click beside it too
        page.keyboard.press("Escape")
        assert page.is_visible("#maker") and not page.is_visible("#maker .pickRow")
        page.click("#maker .pick summary")
        page.click("#makerTitle")
        assert not page.is_visible("#maker .pickRow")
        page.evaluate("prompt = () => 'Mit Stil'")
        page.click("#makerSave")
        k.wait_text("#makerInfo", "gespeichert")
        assert k.stored["/userdata/characters.json"]["Mit Stil"]["loras"] == [{"name": "stil.safetensors", "strength": 0.7}]
        page.fill("#makerCount", "1")
        page.click("#makerGo")
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert model_chain(k.jobs[-1])[:1] == ["stil.safetensors"], model_chain(k.jobs[-1])
        # The scenes: a person that is ticked is the one to be seen
        page.click("#catalogOpen")
        page.wait_for_selector(".sceneRow")
        assert summary("catalog") == "stil (0,7)" and k.value("#catalogWho") == "" and k.value("#catalogModel") == KREA
        page.click("#catalog .pick summary")
        pick("catalog", "stil").locator("[type=checkbox]").uncheck()
        pick("catalog", "zweite").locator("[type=checkbox]").check()
        assert k.value("#catalogWho") == "mia" and summary("catalog") == "zweite (1)"
        page.click("#catalogTitle")
        page.check(".sceneRow:has(b:text-is('Kletterhalle')) input")
        page.click("#catalogGo")
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert "zweite.safetensors" in model_chain(k.jobs[-1]) and "stil.safetensors" not in model_chain(k.jobs[-1])
        # Another model has other LoRAs
        page.click("#catalogOpen")
        page.select_option("#catalogModel", SDXL)
        assert k.value("#model") == SDXL and summary("catalog") == "Keine ausgewählt" and k.value("#catalogWho") == ""
        page.click("#catalog .pick summary")
        assert page.locator("#catalog .pickRow").count() == 1 and pick("catalog", "alt").count() == 1
        page.click("#catalogClose")
        # The kept character brings its LoRAs back
        page.click("#makerOpen")
        page.select_option("#makerSaved", "Mit Stil")
        assert summary("maker") == "stil (0,7)" and k.value("#model") == KREA
        page.click("#makerClose")
        # A photo that may show a real person: no LoRAs here either
        assert is_locked(k, png())
        for window in ("catalog", "maker"):
            page.click(f"#{window}Open")
            page.click(f"#{window} .pick summary")
            assert page.locator(f"#{window} .pickRow").count() == 0 and "gesperrt" in k.text(f"#{window} .pickRows")
            if window == "catalog":
                page.click("#catalogClose")
        # So none is used in secret either, although one is still ticked in the form
        assert page.evaluate("chosenLoras().length") and not k.text("#makerInfo").startswith("Das Gesicht")
        jobs = len(k.jobs)
        page.fill("#makerCount", "1")
        page.click("#makerGo")
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert len(k.jobs) == jobs + 1 and not {"stil.safetensors", "zweite.safetensors"} & set(model_chain(k.jobs[-1]))


def test_trigger_words():
    """Both windows put the trigger words before the prompt and offer those of the ticked LoRAs."""
    with maindory() as k:
        page = k.page
        page.evaluate("loraTriggers.all['stil.safetensors'] = ['kinolook7', 'film grain']")

        def offered(window):
            return page.eval_on_selector_all(f"#{window} .triggers button", "all => all.map(x => x.textContent)")

        def done():
            page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        plain = k.text("#makerText")
        assert offered("maker") == [] and page.is_hidden("#maker .triggers .choices")
        page.click("#maker .pick summary")
        page.check("#maker .pickRow:has(label:has-text('stil')) [type=checkbox]")
        assert offered("maker") == ["+ kinolook7", "+ film grain"] and k.text("#makerText") == plain, "nothing by itself"
        page.click("#makerTitle")
        page.click("#maker .triggers button")
        assert k.value("#makerTriggers") == "kinolook7" and offered("maker") == ["+ film grain"] and k.text("#makerText") == "kinolook7, " + plain
        page.fill("#makerTriggers", " mein  Wort , kinolook7, ")
        assert k.text("#makerText") == "mein Wort, kinolook7, " + plain
        page.fill("#makerCount", "2")
        page.evaluate("prompt = () => 'Mit Wort'")
        page.click("#makerSave")
        k.wait_text("#makerInfo", "gespeichert")
        page.click("#makerGo")
        done()
        texts = [g["prompt"]["inputs"]["text"] for g in k.jobs]
        assert len(set(texts)) == 2 and all(x.startswith("mein Wort, kinolook7, Head-and-shoulders photo") for x in texts), texts
        assert k.jobs[0]["save"]["_meta"]["person"]["triggers"] == "mein Wort, kinolook7"
        # Still there after a reload, gone with a reset, back with the kept character
        k.open()
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        assert k.text("#makerText").startswith("mein Wort, kinolook7, Head")
        page.click("#makerReset")
        assert k.value("#makerTriggers") == "" and k.text("#makerText").startswith("Head")
        page.select_option("#makerSaved", "Mit Wort")
        assert k.text("#makerText").startswith("mein Wort, kinolook7, Head")
        page.click("#makerClose")
        # The scenes: before the one to be seen; a word that is there already is not offered again
        page.evaluate("loraTriggers.all['stil.safetensors'] = ['kinolook7', 'film grain']")
        page.click("#catalogOpen")
        page.wait_for_selector(".sceneRow")
        assert offered("catalog") == ["+ kinolook7", "+ film grain"]
        page.fill("#catalogWho", "kinolook7 man")
        assert offered("catalog") == ["+ film grain"]
        page.click("#catalog .triggers button")
        page.check(".sceneRow:has(b:text-is('Kletterhalle')) input")
        page.click("#catalogGo")
        done()
        assert k.value("#scene") == "film grain, kinolook7 man" and k.jobs[-1]["prompt"]["inputs"]["text"].startswith("film grain, kinolook7 man")


def test_karten():
    """Cards: the words stand in quotation marks, own words stay, and neither LoRAs nor the size of the form count."""
    with maindory() as k:
        page = k.page
        tick(k, "stil.safetensors")
        page.keyboard.press("Alt+9")
        page.wait_for_selector("#cards[open]")
        year = page.evaluate("cardYear()")
        assert (k.value("#cards-text"), k.value("#cards-line"), k.value("#cards-size"), k.value("#cards-shape"), k.value("#cards-font")) == ("Frohes neues Jahr", year, "0.5", "9:16", "Gold")
        assert f'letters with fine sparkles spell exactly "Frohes neues Jahr", and right below in the same lettering, smaller, "{year}".' in k.text("#cardsPlain")
        # Every occasion gives a complete text, and what it brings goes with the next one
        for text, line, plain in page.evaluate("""[...document.querySelector("#cards-occasion").options].map(o => { const x = document.querySelector("#cards-occasion"); x.value = o.value; x.dispatchEvent(new Event("input", { bubbles: true }));
                return [document.querySelector("#cards-text").value, document.querySelector("#cards-line").value, document.querySelector("#cardsPlain").textContent]; })""")[1:]:
            assert line == "" and f'exactly "{text}". The words' in plain and "undefined" not in plain and "{" not in plain, plain
        assert k.value("#cards-text") == "", "the own occasion has no words"
        page.click("#cardsGo")
        assert page.is_visible("#cards") and not k.jobs
        # The animal is not drawn by chance, and its look does not add a second one
        page.select_option("#cards-occasion", "Abschied vom Tier")
        assert k.value("#cards-motif") == "Hund" and k.text("#cardsPlain").count("A dog walks calmly across a softly glowing rainbow bridge") == 1
        page.select_option("#cards-motif", "Katze")
        page.fill("#cards-extra", "grau getigert")
        assert "A cat walks" in k.text("#cardsPlain") and "The animal looks like this: grau getigert. Across" in k.text("#cardsPlain") and "Also" not in k.text("#cardsPlain")
        page.fill("#cards-extra", "")
        page.select_option("#cards-occasion", "Geburtstag")
        assert k.value("#cards-motif") == ""
        page.click("#cardsIdeas button:has-text('Hoch sollst')")
        assert '"Hoch sollst du leben"' in k.text("#cardsPlain")
        page.fill("#cards-text", 'Hallo "Max"')
        page.fill("#cards-line", "Liebe Oma")
        page.select_option("#cards-occasion", "Weihnachten")
        assert k.value("#cards-text") == 'Hallo "Max"' and k.value("#cards-line") == "Liebe Oma" and """exactly "Hallo 'Max'", and""" in k.text("#cardsPlain")
        page.fill("#cards-extra", "viel Schnee")
        page.select_option("#cards-font", "")
        first = k.text("#cardsPlain")
        assert "Also visible: viel Schnee. Across" in first
        page.click("#cardsGo")
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        assert len(k.jobs) == 4 == len({g["prompt"]["inputs"]["text"] for g in k.jobs}) and k.jobs[0]["prompt"]["inputs"]["text"] == first
        assert not any("stil.safetensors" in model_chain(g) for g in k.jobs) and k.value("#size") == "1"
        size = k.jobs[0]["latent"]["inputs"]
        assert size["width"] * size["height"] < 0.55 * 2 ** 20 and size["width"] < 0.6 * size["height"], size
        # Still there after a reload, the text can be taken over
        k.open()
        page.click("#cardsOpen")
        page.wait_for_selector("#cards[open]")
        assert (k.value("#cards-occasion"), k.value("#cards-text"), k.value("#cards-line"), k.value("#cards-font")) == ("Weihnachten", 'Hallo "Max"', "Liebe Oma", "")
        text = k.text("#cardsPlain")
        page.click("#cardsUse")
        assert (k.value("#scene"), k.value("#format"), k.value("#size")) == (text, "9:16", "0.5") and page.is_hidden("#cards")
        page.click("#cardsOpen")
        page.wait_for_selector("#cards[open]")
        page.click("#cardsReset")
        assert (k.value("#cards-text"), k.value("#cards-line"), k.value("#cards-extra")) == ("Frohes neues Jahr", year, "")


def test_charakter_anpassen():
    with maindory() as k:
        page = k.page
        # The features can be read back from every text, for pictures made before they were stored
        wrong = page.evaluate("""() => { const all = []; for (const shot of ['Porträt', 'Oberkörper', 'Ganze Figur']) for (const dress of ['', 'Unterwäsche']) {
            setMaker({ shot, dress, marks: ['Brille', 'Narbe'] }); all.push(...drawPeople(150)); }
            setMaker();
            return all.flatMap(({ text, chosen }, i) => { const triggers = i % 2 ? 'kinolook7, film grain' : '', read = readPerson(withTriggers(triggers, withExtra(text, 'eine Kette')));
                return Object.entries({ ...chosen, extra: 'eine Kette', triggers }).filter(([id, x]) => String(read[id]) !== String(x) && !(id === 'curl' && !/(straight|wavy|curly|coiled) [a-z -]+ hair/.test(text)) && !(id === 'hair' && chosen.cut === 'Glatze')).map(x => [x, read[x[0]], text]); }); }""")
        assert not wrong, wrong[:3]
        odd = page.evaluate("""() => Array.from({ length: 20 }, () => drawPeople(50)).flat().filter(({ chosen: x }) => ![x.curl, ""].includes(curlOf(x.cut)) || x.curl === "Kraus" && MAKER_FIELDS.cut[1].find(y => y[0] === x.cut)[2].includes("loose")).map(x => x.note)""")
        assert not odd, odd[:3]
        assert page.evaluate("[readPerson('Ein Baum'), readPerson(undefined)]") == [None, None]
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        page.select_option("#maker-sex", "Frau")
        page.select_option("#maker-cut", "Bob")
        page.fill("#makerExtra", "eine Kette")
        page.fill("#makerCount", "2")
        page.click("#makerGo")
        page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
        made, text = k.jobs[-1], k.jobs[-1]["prompt"]["inputs"]["text"]
        person = made["save"]["_meta"]["person"]
        assert person["cut"] == "Bob" and person["nose"] and person["extra"] == "eine Kette", person

        def view(name):
            page.evaluate("async name => { if (!pictures.includes(name)) pictures.unshift(name); await showPicture(pictures.indexOf(name)); }", name)
        plain, = k.create("Ein Baum")
        k.pictures["baum.png"], k.pictures["neu.png"] = png(64, 64, plain), png(832, 1248, made)
        old = copy.deepcopy(made)
        del old["save"]["_meta"]
        k.pictures["alt.png"] = png(832, 1248, old)
        view("baum.png")
        assert page.is_hidden("#toMaker") and "Charakter" not in k.text("#facts")
        for name in ("neu.png", "alt.png"):
            page.evaluate("document.querySelector('#viewer').open || document.querySelector('#viewer').showModal()")
            view(name)
            assert f"Nase: {person['nose']}" in k.text("#facts") and "Frisur: Bob" in k.text("#facts")
            page.click("#toMaker")
            page.wait_for_selector("#maker[open]")
            assert k.text("#makerText") == text and k.value("#makerCount") == "1" and page.is_checked("#makerSame"), "exactly this person"
            page.select_option("#maker-cut", "Dutt")
            count = len(k.jobs)
            page.click("#makerGo")
            page.wait_for_function("!working && document.querySelector('#status').textContent.startsWith('Fertig')")
            new, = k.jobs[count:]
            assert "neat bun" in new["prompt"]["inputs"]["text"] and " bob " not in new["prompt"]["inputs"]["text"]
            assert new["sample"]["inputs"]["seed"] == made["sample"]["inputs"]["seed"] and new["prompt"]["inputs"]["text"].split("She has")[0] == text.split("She has")[0]
        page.click("#makerOpen")
        page.wait_for_selector("#maker[open]")
        assert page.is_hidden("#makerSameBox"), "only for the person of a picture"


def test_kibild():
    with maindory() as k:
        k.page.click("#jump [data-to=toolsTitle]")
        k.page.click("#toolChoice [data-tool=detect]")

        def judge(*scores, files=1):
            k.scores = list(scores)
            k.page.set_input_files("#toolFiles", [file(f"bild{i}.png", png()) for i in range(files)])
            k.page.click("#toolGo")
            k.page.wait_for_function("!document.querySelector('#toolGo').disabled")
            return [x.inner_text().strip() for x in k.page.locator("#toolShown .picked").all()]
        assert judge(.9999, .5, .0001, files=4) == ["99 % KI", "50 % KI", "1 % KI", ""], "each value below its own picture"
        assert k.page.locator("#toolShown .likely").count() == 1
        assert "bild3.png" in k.text("#toolInfo") and "kein Bild" in k.text("#toolInfo"), "one bad file must not stop the others"
        assert not k.jobs and not k.uploads, "the picture goes nowhere else"
        k.scores = [.2] * 4
        k.page.click("#toolGo")
        k.page.wait_for_function("!document.querySelector('#toolGo').disabled")
        assert k.page.locator("#toolShown p").all_inner_texts() == ["20 % KI"] * 4, "a second run replaces the values"
        k.page.click("#toolChoice [data-tool=read]")
        assert not k.page.locator("#toolShown p").count(), "they belong to this tool only"
        k.page.click("#toolChoice [data-tool=changed]")
        k.page.click("#toolGo")
        k.page.wait_for_function("document.querySelectorAll('#toolMaps img').length === 4 && !document.querySelector('#toolGo').disabled")
        assert k.page.evaluate("[...document.querySelectorAll('#toolMaps img')].every(x => x.naturalWidth === 64)"), "the maps can be seen"
        assert not k.jobs and not k.uploads
        k.page.click("#toolShown .picked button >> nth=0")
        k.page.click("#toolChoice [data-tool=detect]")
        assert not k.page.locator("#toolMaps img").count(), "they belong to this tool only"
    with maindory(missing={"ai_detection", "trufor"}) as k:
        assert k.page.is_hidden("#toolChoice [data-tool=detect]") and k.page.is_hidden("#toolChoice [data-tool=changed]")


def test_auslesen():
    words = "Ein Bär im Schnee\nNegative prompt: Text\nSteps: 9, Sampler: DPM++ 2M, Seed: 77, Size: 512x768"

    def jpg(code, tiff=None):
        exif, out = Image.Exif(), BytesIO()
        exif.get_ifd(0x8769)[0x9286] = code
        Image.new("RGB", (8, 8)).save(out, tiff or "JPEG", exif=exif)
        return out.getvalue()

    def written(kind, data):
        whole = png()
        return whole[:33] + struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data)) + whole[33:]
    with maindory() as k:
        k.page.click("#jump [data-to=toolsTitle]")
        k.page.click("#toolChoice [data-tool=read]")

        def read(content):
            k.page.set_input_files("#toolFiles", file("bild.png", content))
            k.page.click("#toolGo")
            k.page.wait_for_function("!document.querySelector('#toolGo').disabled")
            return k.text("#toolFacts") if k.page.is_visible("#toolFound") else k.text("#toolInfo")
        for content in (jpg(b"UNICODE\0" + words.encode("utf-16be")), jpg(b"UNICODE\0" + words.encode("utf-16le")), jpg(b"ASCII\0\0\0" + words.encode()), jpg(b"UNICODE\0" + words.encode("utf-16be"), "WEBP"),
                        written(b"tEXt", b"parameters\0" + words.encode("latin1")), written(b"iTXt", b"parameters\0\0\0de\0Werte\0" + words.encode())):
            assert words in read(content), read(content)
        k.page.click("#toolUse")
        take(k)
        k.page.wait_for_function("document.querySelector('#seed').value === '77'")
        assert k.value("#scene") == "Ein Bär im Schnee" and k.value("#steps") == "9" and k.value("#sampler") == "dpmpp_2m"
        k.create("Ein Baum")
        own = k.jobs[-1]
        k.page.fill("#scene", "")
        assert "Ein Baum" in read(png(graph=own))
        k.page.click("#toolUse")
        take(k)
        k.page.wait_for_function("document.querySelector('#scene').value === 'Ein Baum'")
        foreign = {"1": {"class_type": "CLIPTextEncode", "inputs": {"text": "a red fox"}}, "2": {"class_type": "SamplerCustomAdvanced", "inputs": {}}}
        assert "a red fox" in read(png(graph=foreign))
        assert "a red fox" in read(png(graph={**foreign, "3": {"class_type": "KSampler", "inputs": {"positive": 5}}})), "a graph this page does not understand"
        assert "kein Prompt" in read(png()) and "kein Prompt" in read(jpg(b"")) and "kein Prompt" in read(b"\xff\xd8Exif\0\0II*\0\xff\xff\xff\xff")


def test_uebernehmen():
    """Everything a picture brings along can be chosen and corrected, or left out."""
    with maindory() as k:
        page = k.page
        line = lambda label: page.locator("#takeRows .takeRow").filter(has=page.get_by_text(label, exact=True))
        box = lambda label: line(label).locator("[type=checkbox]")
        tick(k, "stil.safetensors", "0.7")
        page.select_option("#format", "3:4")
        page.evaluate("document.querySelector('#exact').open = true")
        page.fill("#steps", "11")
        made, = k.create("Ein Haus am See")
        picture = png(1024, 1024, made)
        k.clear()
        # Nothing: the form stays as it is
        page.fill("#scene", "mein Text")
        k.gallery(list(k.pictures)[-1])
        page.click("#reuse")
        page.wait_for_selector("#taker[open]")
        assert line("Prompt").locator("textarea").input_value() == "Ein Haus am See" and line("LoRA").locator("[type=number]").input_value() == "0.7"
        take(k, False)
        assert page.is_visible("#viewer") and k.value("#scene") == "mein Text" and k.value("#steps") == "8" and not page.locator(".lora :checked").count()
        # Only two things, both corrected
        page.click("#reuse")
        page.wait_for_selector("#taker[open]")
        page.click("#takeAll")
        assert page.is_disabled("#takeGo") and page.text_content("#takeAll") == "Alle ankreuzen"
        line("LoRA").locator("[type=number]").fill("0.5")
        assert box("LoRA").is_checked() and not box("Prompt").is_checked(), "a corrected value is meant to be taken"
        line("Schritte").locator("input[type=number]").fill("500")
        page.click("#takeGo")
        assert page.is_visible("#taker"), "500 steps are too many"
        line("Schritte").locator("input[type=number]").fill("13")
        take(k)
        page.wait_for_selector("#viewer", state="hidden")
        assert k.value("#scene") == "mein Text" and k.value("#steps") == "13" and k.value("#seed") != str(made["sample"]["inputs"]["seed"]) and not page.is_checked("#keep")
        assert k.value('.lora[data-name="stil.safetensors"] [type=number]') == "0.5" and k.value("#width") == ""

        # Choosing it as the picture to edit offers the same, without its size
        k.clear()
        page.set_input_files("#photo", file("haus.png", picture))
        page.wait_for_selector("#taker[open]")
        assert not line("Breite und Höhe").count() and line("Prompt").count()
        line("Prompt").locator("textarea").fill("Ein rotes Haus am See")
        take(k)
        assert k.value("#scene") == "Ein rotes Haus am See" and k.value("#steps") == "11" and page.is_visible("#preview")
        page.set_input_files("#photo", file("leer.png", png()))
        k.wait_text("#origin", "gesperrt")
        page.wait_for_timeout(200)
        assert page.is_hidden("#taker"), "nothing to take"

        # A picture of another program: names that do not exist here, and the lock for photos stays
        words = "Ein Bär <lora:fremd:0.6> <lora:zweite:0.8>\nNegative prompt: Text\nSteps: 9, Sampler: DPM++ 2M Karras, CFG scale: 5, Seed: 77, Size: 512x770, Model: unbekannt"
        data = b"parameters\0" + words.encode("latin1")
        whole = png()
        foreign = file("fremd.png", whole[:33] + struct.pack(">I", len(data)) + b"tEXt" + data + struct.pack(">I", zlib.crc32(b"tEXt" + data)) + whole[33:])
        k.clear()
        page.set_input_files("#photo", foreign)
        page.wait_for_selector("#taker[open]")
        assert box("LoRA").first.is_disabled() and "gesperrt" in line("LoRA").first.text_content() and not box("Modell").is_checked()
        assert line("Modell").locator(f"option[value='{REBUILT}']").is_disabled() if line("Modell").locator(f"option[value='{REBUILT}']").count() else True
        take(k)
        assert k.value("#scene") == "Ein Bär" and k.value("#sampler") == "dpmpp_2m" and k.value("#scheduler") == "karras" and page.evaluate("locked") and not page.locator(".lora :checked").count()
        k.clear()
        page.click("#jump [data-to=toolsTitle]")
        page.click("#toolChoice [data-tool=read]")
        page.set_input_files("#toolFiles", foreign)
        page.click("#toolGo")
        page.wait_for_selector("#toolFound:not([hidden])")
        page.click("#toolUse")
        page.wait_for_selector("#taker[open]")
        assert not box("LoRA").nth(0).is_checked() and "Nicht installiert: fremd" in line("LoRA").nth(0).text_content() and box("LoRA").nth(1).is_checked()
        assert line("CFG").is_hidden(), "Krea 2 does not use it"
        line("LoRA").nth(0).locator("select").select_option("stil.safetensors")
        assert box("LoRA").nth(0).is_checked()
        assert [x.input_value() for x in line("Breite und Höhe").locator("input[type=number]").all()] == ["512", "768"]
        # The model decides which LoRAs fit
        line("Modell").locator("select").select_option(SDXL)
        assert line("CFG").is_visible() and not box("LoRA").nth(1).is_checked()
        line("Modell").locator("select").select_option(KREA)
        line("LoRA").nth(0).locator("select").select_option("stil.safetensors")
        line("LoRA").nth(1).locator("select").select_option("zweite.safetensors")
        take(k)
        page.wait_for_function("document.querySelector('#seed').value === '77'")
        assert [k.value(f'.lora[data-name="{x}"] [type=number]') for x in ("stil.safetensors", "zweite.safetensors")] == ["0.6", "0.8"]
        assert k.value("#width") == "512" and k.value("#height") == "768" and k.value("#steps") == "9"


def test_prompt_einfuegen():
    """A pasted text with values opens the same window, and a file with another name is remembered."""
    with maindory() as k:
        page = k.page
        line = lambda start: page.locator("#takeRows .takeRow").filter(has=page.locator("label", has_text=re.compile("^" + start)))
        # Like Ctrl+V, but without the real clipboard
        paste = lambda text: page.evaluate("text => { const f = document.querySelector('#scene'); f.focus(); f.dispatchEvent(new Event('paste')); document.execCommand('insertText', false, text); }", text)
        words = "Ein Bär <lora:Stil alt v2:0.6>\nNegative prompt: Text\nSteps: 9, Sampler: DPM++ 2M, Seed: 77, Size: 512x768, Model: unbekannt"
        page.fill("#scene", "mein Text ")
        page.evaluate("document.querySelector('#scenesFold').open = true")
        page.fill("#scenes", "am See")
        paste("ohne Werte")
        page.wait_for_timeout(200)
        assert page.is_hidden("#taker") and k.value("#scene") == "mein Text ohne Werte"
        paste(words)
        page.wait_for_selector("#taker[open]")
        assert page.text_content("#takerTitle") == "Aus dem Prompt übernehmen" and line("Prompt").locator("textarea").input_value().endswith("Ein Bär")
        assert not line("LoRA").locator("[type=checkbox]").is_checked() and line("LoRA").locator("option").nth(1).get_attribute("value") == "stil.safetensors", "the most alike comes first"
        take(k, False)
        assert k.value("#scene") == "mein Text ohne Werte" and k.value("#steps") == "8" and k.value("#seed") == ""
        page.fill("#scene", "")
        paste(words)
        page.wait_for_selector("#taker[open]")
        line("LoRA").locator("select").select_option("stil.safetensors")
        take(k)
        assert k.value("#scene") == "Ein Bär" and k.value("#scenes") == "am See" and k.value("#steps") == "9" and k.value("#seed") == "77" and k.value("#width") == "512"
        assert k.value('.lora[data-name="stil.safetensors"] [type=number]') == "0.6" and k.stored["/userdata/lora-aliases.json"] == {"stilaltv2": "stil.safetensors"}
        # Known from now on, also for a text that was not pasted
        k.clear()
        page.fill("#scene", words)
        page.click("#go")
        page.wait_for_selector("#taker[open]")
        assert line("LoRA").locator("[type=checkbox]").is_checked() and "dort „Stil alt v2“" in line("LoRA").text_content()
        take(k, False)
        k.wait_text("#status", "sie sind jetzt entfernt")
        assert k.value("#scene") == "Ein Bär" and not k.jobs


def test_fehler():
    with maindory() as k:
        k.failure = "CUDA out of memory"
        k.create("Ein Baum")
        assert "Speicher der Grafikkarte reicht nicht" in k.text("#status")
        k.page.click("#waiting button")  # it stays in the list until it is removed
        k.failure = "gone"
        k.create()
        assert "mittendrin beendet" in k.text("#status")
        k.page.click("#waiting button")  # it would go on first
        assert k.page.is_hidden("#resume")
        k.failure, k.running = None, True
        k.page.click("#go")
        k.wait_text("#go", "einreihen")
        for _ in range(200):
            if len(k.jobs) < 3:
                k.page.wait_for_timeout(20)
        assert len(k.jobs) == 3
        k.page.wait_for_timeout(100)
        k.page.click("#cancel")
        k.wait_text("#status", "Abgebrochen")
        assert ("/interrupt", {"prompt_id": "2"}) in k.posts, k.posts
        k.running = False
        k.create()
        assert k.text("#status").startswith("Fertig")


def test_wartende_bilder():
    """The button counts the pictures that wait, without the one being made."""
    with maindory() as k:
        page = k.page
        shows = lambda text: page.wait_for_function("text => document.querySelector('#go').textContent === text", arg=text)
        k.running = True
        page.fill("#scene", "Ein Baum")
        page.click("#go")
        shows("Bild einreihen")
        page.click("#go")
        shows("Bild einreihen\u00a0(1)")
        page.fill("#count", "4")
        shows("4 Bilder einreihen\u00a0(1)")
        page.click("#go")
        shows("4 Bilder einreihen\u00a0(5)")
        page.locator("#waiting button").first.click()
        shows("4 Bilder einreihen\u00a0(4)")
        assert page.get_attribute("#go", "title") == "4 Bilder warten · Strg+Enter"
        page.click("#cancel")
        shows("4 Bilder einreihen\u00a0(3)")  # the first of the four has begun
        page.wait_for_selector("#stop:enabled")
        page.click("#stop")
        shows("4 Bilder einreihen")
        k.running = False
        shows("4 Bilder erstellen")


def test_fehlende_modelle():
    with maindory() as k:
        k.page.evaluate("document.querySelector('#toolsFold').open = true")
        assert k.page.is_visible("#poseBox") and k.page.is_visible("#way")
    with maindory(missing={POSE_LORA, "seedvr2_ema_vae_fp16.safetensors", "birefnet.safetensors", KREA}) as k:
        k.page.evaluate("document.querySelector('#toolsFold').open = true")
        assert k.page.is_hidden("#poseBox") and k.page.is_hidden("#way") and k.page.is_visible("#toolFiles")
        assert KREA not in k.page.locator("#model option").evaluate_all("x => x.map(o => o.value)")
        k.create("Ein Baum")
        k.gallery(next(iter(k.pictures)))
        assert k.page.is_hidden("#cutOut")


def test_aufteilung():
    with maindory(width=1900) as k:
        page = k.page

        def widths():
            return page.evaluate("[document.querySelector('#form').offsetWidth, document.querySelector('#view').offsetWidth]")

        def drag(by):
            x = page.locator("#divider").bounding_box()["x"] + 8
            page.mouse.move(x, 400)
            page.mouse.down()
            page.mouse.move(x + by, 400, steps=4)
            page.mouse.up()

        def fits():
            return page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        left, right = widths()
        drag(200)
        assert widths() == [left + 200, right - 200] and fits()
        k.open()
        assert widths()[0] == left + 200, "kept after a reload"
        k.clear()
        assert widths()[0] == left + 200, "kept after clearing the form"
        drag(3000)
        assert widths()[1] == 400
        drag(-3000)
        assert widths()[0] == 340 and fits()
        page.focus("#divider")
        page.keyboard.press("ArrowRight")
        assert widths()[0] == 360
        page.dblclick("#divider", position={"x": 8, "y": 300})
        assert widths() == [left, right]
        for width in (1010, 390):
            page.set_viewport_size({"width": width, "height": 800})
            assert fits() and page.is_visible("#divider") == (width > 1000), width


def test_update():
    """The hint for a new version, and the real installer with -Update in a folder that only looks like an installation."""
    with maindory() as k:
        page = k.page
        page.wait_for_timeout(500)
        assert page.is_hidden("#updateHint"), "nothing known: no hint"
        k.version = {"update": True, "newest": {"mAIndory": "999.1.0.0", "comfy": "0.50.0"}}
        page.reload()
        k.wait_text("#updateHint", "Neue Version 999.1.0.0")
        k.failure = "Das ging schief."
        page.click("#updateHint")
        page.click("#update")
        k.wait_text("#updateSaid", "Das ging schief")
        k.failure, k.running = None, True
        page.click("#update")
        page.wait_for_selector("#restartAsk[open]")
        k.wait_text("#restartInfo", "Es läuft noch ein Auftrag")
        assert page.is_hidden("#updateAsk") and page.is_hidden("#updateHint") and page.is_visible("#restartHint")
        k.running, k.version = False, {}
        with page.expect_navigation():
            page.click("#restart")
        k.ready()
        assert page.is_hidden("#updateHint") and [x for x, _ in k.posts if x in ("update", "restart")] == ["update", "update", "restart", "restart"], k.posts
        # Debian: only the link
        k.version = {"update": False, "newest": {"mAIndory": "999.1.0.0", "comfy": "0.50.0"}}
        page.reload()
        k.wait_text("#updateHint", "Neue Version")
        page.click("#updateHint")
        k.wait_text("#updateInfo", "Herunterladen")

    sys.path.insert(0, str(APP))
    from erneuern import load
    icon = "(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'mAIndory.lnk')).Arguments"
    desktop = lambda: subprocess.run(["powershell", "-NoProfile", "-Command", icon], capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory(prefix="mAIndory alt ") as folder:
        home, before = Path(folder).resolve() / "Mein mAIndory", desktop()
        with zipfile.ZipFile(Path(folder, "neu.zip"), "w") as z:
            z.writestr("mAIndory-dev/", "")
            for path in [ROOT / "Install-mAIndory.ps1", *(ROOT / "app").rglob("*")]:
                if path.is_file() and "__pycache__" not in path.parts:
                    z.write(path, "mAIndory-dev/" + path.relative_to(ROOT).as_posix())
        for name in ("ComfyUI/main.py", "python_embeded/python.exe", "python_embeded/Lib/site-packages/torch/version.py", "ComfyUI/models/vae_approx/lighttaew2_1.safetensors", "start.ps1",
                     *(f"ComfyUI/custom_nodes/{x}/alt" for x in re.findall(r"@{ Folder = '([^']+)'", (ROOT / "Install-mAIndory.ps1").read_text(encoding="utf-8-sig")))):
            (home / name).parent.mkdir(parents=True, exist_ok=True)
            (home / name).write_text("hip: str = '7.2'")
        (home / "mAIndory.ini").write_text("Bilder=D:\\Größe\nBranch=main\n", encoding="utf-8-sig")
        load(Path(folder, "neu.zip").as_uri(), str(home))
        for made, source in [("start.ps1", "start.ps1"), ("helfer/helfer.py", "helfer/helfer.py"), ("ComfyUI/custom_nodes/mAIndory/web/index.html", "mAIndory/web/index.html"), ("ComfyUI/custom_nodes/mAIndory/erneuern.py", "mAIndory/erneuern.py")]:
            assert (home / made).read_bytes() == (ROOT / "app" / source).read_bytes(), made
        ini = (home / "mAIndory.ini").read_text(encoding="utf-8-sig")
        assert "Bilder=D:\\Größe" in ini and "Branch=main" in ini and (home / "ComfyUI/main.py").read_text().startswith("hip"), ini
        assert not list((home / "ComfyUI/models").rglob("krea2*")) and desktop() == before, "no download, and the icon of another folder stays"
        (home / "python_embeded/python.exe").unlink()
        try:
            load(Path(folder, "neu.zip").as_uri(), str(home))
        except OSError as err:
            assert "Error:" in str(err), err
        else:
            assert False, "a failed update must be told"


def test_zahnrad():
    with maindory() as k:
        page = k.page
        assert page.is_hidden("#keyHint")
        page.click("#settingsOpen")
        page.wait_for_function("document.querySelector('#iniBilder').value")
        assert k.value("#iniBranch") == "main" and k.value("#iniTurbo") == "aus" and page.is_hidden("#restartAsk") and page.is_hidden("#restartHint")
        page.fill("#iniBilder", "falsch")
        page.click("#iniSave")
        k.wait_text("#iniInfo", "gibt es nicht")
        assert page.is_hidden("#restartAsk")
        # The archive counts at once, its buttons too
        page.fill("#iniBilder", "D:\\Bilder")
        k.chosen = "F:\\Archiv"
        page.click('.folderPick[data-field="iniArchiv"]')
        k.wait_text("#iniInfo", "Jetzt noch auf „Speichern“")
        assert k.value("#iniArchiv") == "F:\\Archiv" and k.posts[-1] == ("folder", {"start": "", "title": "Archivordner"})
        page.click("#iniSave")
        k.wait_text("#iniInfo", "gilt ab sofort")
        assert page.is_hidden("#restartAsk") and page.is_hidden("#restartHint") and page.evaluate("hasArchive")
        # Closed without a choice, already open elsewhere
        k.chosen = ""
        page.click('.folderPick[data-field="iniBilder"]')
        page.wait_for_function("!document.querySelector('#iniInfo').textContent")
        assert k.value("#iniBilder") == "D:\\Bilder"
        k.chosen = None
        page.click('.folderPick[data-field="iniModelle"]')
        k.wait_text("#iniInfo", "schon offen")
        # What needs a restart says so, and goes on saying it
        page.fill("#iniBilder", " E:\\Neu ")
        page.select_option("#iniTurbo", "an")
        page.click("#iniSave")
        page.wait_for_selector("#restartAsk[open]")
        assert "muss mAIndory neu starten" in k.text("#restartInfo") and "Neustart" in k.text("#iniInfo")
        page.click("#restartLater")
        page.click("#settingsClose")
        assert page.is_visible("#restartHint")
        page.reload()
        k.ready()
        page.wait_for_selector("#restartHint:not([hidden])")
        page.evaluate("scrollTo(0, 9999)")
        assert 0 <= page.locator("#restartHint").bounding_box()["y"] < 52
        page.click("#restartHint")
        k.running = True
        page.click("#restart")
        k.wait_text("#restartInfo", "Es läuft noch ein Auftrag")
        assert page.is_enabled("#restart") and page.is_enabled("#restartLater")
        k.running = False
        assert k.settings == {"Bilder": "E:\\Neu", "Modelle": "D:\\Modelle", "Archiv": "F:\\Archiv", "SkySend": "", "Branch": "main", "Turbo": "an", "GemmaTurbo": "aus"}, k.settings
        with page.expect_navigation():
            page.click("#restart")
        k.ready()
        assert ("restart", {}) in k.posts
        # From another device the window for folders would open where nobody sees it
        k.choose = False
        page.click("#settingsOpen")
        page.wait_for_function("document.querySelector('#iniBilder').value")
        assert page.is_hidden("#restartHint") and not page.locator(".folderPick:visible").count()
        k.errors.clear()  # the browser itself reports the refused ones


def test_schliessen():
    with maindory() as k:
        page, asked = k.page, []
        page.on("dialog", lambda d: asked.append(d.type))
        # Playwright does not see beacons, so they are counted
        page.add_init_script("navigator.sendBeacon = address => { localStorage.sent = (localStorage.sent ?? '') + address + ' '; return true; }")
        page.reload()
        k.ready()
        page.evaluate("localStorage.removeItem('sent')")
        page.fill("#scene", "x")  # a browser only asks after something was done

        def leave():
            asked.clear()
            page.reload()
            k.ready()
            page.fill("#scene", "x")
            sent = page.evaluate("localStorage.sent ?? ''").split()
            page.evaluate("localStorage.removeItem('sent')")
            return len(asked), sent
        assert leave() == (1, ["/api/mAIndory/closed"]), asked
        page.click("#settingsOpen")
        assert page.is_checked("#askClose") and page.is_checked("#endToo")
        page.uncheck("#askClose")
        k.wait_text("#closeInfo", "Gespeichert")
        page.uncheck("#endToo")
        page.wait_for_function("pageSettings.all.keepRunning")
        page.click("#settingsClose")
        assert leave() == (0, []), asked
        page.click("#settingsOpen")
        assert not page.is_checked("#askClose") and not page.is_checked("#endToo")
        page.check("#askClose")
        page.wait_for_function("!pageSettings.all.closeAtOnce")
        page.evaluate("dispatchEvent(new KeyboardEvent('keydown', { key: 'F5' }))")
        assert leave() == (0, []), "loading again on purpose needs no question"


def test_verschluesseln():
    """Encryption only starts after the key was shown and its end typed in."""
    with maindory() as k:
        page = k.page

        def buttons():
            return page.evaluate("[...document.querySelectorAll('#vaultButtons button')].filter(x => x.offsetParent).map(x => x.id)")

        def actions():
            return [x[1]["action"] for x in k.posts if x[0] == "vault"]
        page.click("#settingsOpen")
        k.wait_text("#vaultState", "0 von 3")
        assert buttons() == ["vaultOn"]
        page.click("#vaultOn")
        page.wait_for_selector("#codeBox", state="visible")
        assert k.text("#code") == CODE and not k.vault["on"]
        page.fill("#codeEnd", "2346")
        page.click("#confirmForm button")
        k.wait_text("#vaultInfo", "nicht die letzten")
        assert actions() == ["create"]
        page.fill("#codeEnd", "2345")
        page.click("#confirmForm button")
        k.wait_text("#vaultInfo", "Eingeschaltet")
        assert k.vault["on"] and k.text("#code") == "" and buttons() == ["vaultAll", "vaultOff", "codeShow"], buttons()

        # Progress, stopping and going on
        k.vault["total"] = 500
        page.click("#vaultAll")
        k.wait_text("#vaultCount", "von 500")
        assert not buttons() and page.is_visible("#vaultBar")
        page.click("#vaultStop")
        k.wait_text("#vaultInfo", "Abgebrochen")
        k.vault["total"] = 2
        page.click("#vaultAll")
        k.wait_text("#vaultInfo", "alle Bilder sind verschlüsselt")
        assert buttons() == ["vaultNone", "vaultOff", "codeShow"], buttons()
        k.vault["total"] = 500
        page.click("#vaultNone")
        k.wait_text("#vaultCount", "Entschlüsselt")
        k.open()  # goes on without the page, which picks it up again
        k.vault["job"]["total"] = 2
        page.click("#settingsOpen")
        k.wait_text("#vaultState", "aus. 0 von")
        assert buttons() == ["vaultOn", "codeShow"]


def test_passwort():
    with maindory() as k:
        page = k.page
        k.vault.update(on=True, has_key=True, ready=True)
        page.click("#settingsOpen")
        k.wait_text("#vaultState", "0 von 3")
        assert page.is_hidden("#oldPassword") and page.is_hidden("#passwordRemove")
        page.fill("#newPassword", "abc")
        page.keyboard.press("End")
        page.keyboard.type("d")
        page.click("#passwordSave")
        k.wait_text("#passwordInfo", "Gespeichert")
        assert k.password == "abcd" and k.value("#newPassword") == ""
        page.click("#codeShow")
        page.fill("#askPassword", "falsch")
        page.click("#askForm button")
        k.wait_text("#vaultInfo", "stimmt nicht")
        assert page.is_hidden("#codeBox")
        page.fill("#askPassword", "abcd")
        page.click("#askForm button")
        page.wait_for_selector("#codeBox", state="visible")
        assert page.is_hidden("#confirmForm")
        page.click("#settingsClose")
        page.wait_for_function("!document.querySelector('#code').textContent")  # not left in a closed window; the browser reports closing a moment later
        page.click("#settingsOpen")
        page.click("#passwordRemove")
        k.wait_text("#passwordInfo", "stimmt nicht")
        page.fill("#oldPassword", "abcd")
        page.click("#passwordRemove")
        k.wait_text("#passwordInfo", "entfernt")
        assert k.password == "" and page.is_hidden("#oldPassword")

        # On another computer
        k.vault["missing"] = True
        k.open()
        page.click("#keyHintOpen")
        page.wait_for_selector("#recoverCode", state="visible")
        page.fill("#recoverCode", "x")
        page.click("#recoverForm button")
        k.wait_text("#vaultInfo", "Tippfehler")
        page.fill("#recoverCode", CODE)
        page.click("#recoverForm button")
        k.wait_text("#vaultInfo", "Der Schlüssel passt")
        assert page.is_hidden("#keyHint") and page.is_hidden("#recoverForm")


def test_systeminfo():
    with maindory() as k:
        page = k.page
        page.click("#helpOpen")
        page.click("#systemOpen")
        k.wait_text("#driveList", "1,0 GB frei von 2,0 GB")
        rows = page.locator("#systemList").inner_text().split("\n")
        for text in ("Testkarte", "8,0 GB", "621.47", "Testprozessor", "8, mit 16 Threads", "32,0 GB", "2.14.1, CUDA 13.0"):
            assert text in rows, (text, rows)
        room = page.locator("#spaceList").inner_text().split("\n")
        assert room[:3] == ["Meine Bilder, auch im Papierkorb", "2,5 GB", "5 Dateien"] and room[-3:] == ["Zusammen", "14,0 GB", "28 Dateien"], room
        assert "Archiv" not in room, "only with an archive"
        assert room[room.index("Modelle") + 1:][:2] == ["512 MB", "1 Datei"] and k.text("#spaceInfo") == ""
        page.click("#systemClose")
        assert page.is_visible("#help")
        # Without an NVIDIA card, and while the old program is still running
        k.gpus, k.space_status = [], 404
        page.click("#systemOpen")
        k.wait_text("#spaceInfo", "einmal neu")
        assert "Keine Grafikkarte" in k.text("#systemList") and "Testprozessor" in k.text("#systemList")
        k.errors.clear()  # the browser itself reports the 404


def test_programme():
    """A click on RAM or CPU lists all programs; every column sorts. On this computer the parts add up to what is in use."""
    with maindory() as k:
        page = k.page
        first = lambda: page.eval_on_selector_all("#programsList tr", "all => all.map(x => x.firstChild.textContent)")
        page.click("#machine summary")
        # Pressed for longer than the time between two readings
        page.hover("#load [data-by=ram]")
        page.mouse.down()
        page.wait_for_timeout(3500)
        page.mouse.up()
        k.wait_text("#programsInfo", "RAM 10,0 von 20,0 GB · CPU 31,8 %")
        assert first() == ["browser.exe (12)", "mAIndory", "Gemeinsam genutzt und Sonstiges", "Grafikspeicher im RAM", "Zip.exe"], first()
        assert page.locator("#programsList tr").first.locator("td").all_inner_texts() == ["browser.exe (12)", "5,0 GB", "25,0", "0,3", ""]
        # Only where Windows allows it; pressed for longer than the time between two readings
        out = page.locator("#programsList button")
        assert out.count() == 1 and out.get_attribute("data-file") == "browser.exe"
        out.hover()
        page.mouse.down()
        page.wait_for_timeout(2500)
        page.mouse.up()
        k.wait_text("#programsSaid", "browser.exe: 3,0 GB aus dem RAM verschoben.")
        assert k.posts[-1] == ("programs", {"name": "browser.exe"})
        page.click("#programs [data-by=cpu]")
        assert first()[:3] == ["Zip.exe", "mAIndory", "browser.exe (12)"] and page.get_attribute("#programs th:nth-child(4)", "aria-sort") == "descending"
        page.click("#programs [data-by=cpu]")
        assert first()[-1] == "Zip.exe" and page.get_attribute("#programs th:nth-child(4)", "aria-sort") == "ascending"
        page.click("#programs [data-by=name]")
        assert first()[0] == "browser.exe (12)" and first()[-1] == "Zip.exe" and page.locator("#programs [aria-sort]").count() == 1
        k.programs["programs"].append(["Neu.exe", 1, 2**30, 0, False])
        page.wait_for_function("document.querySelector('#programsList').textContent.includes('Neu.exe')")
        page.click("#programsClose")
        page.focus("#load [data-by=cpu]")
        page.wait_for_timeout(3500)  # the rows are built anew meanwhile
        page.keyboard.press("Enter")
        page.wait_for_function("document.querySelector('#programsList').firstChild?.textContent.startsWith('Zip.exe')")
    sys.path.insert(0, str(APP))
    import prozesse
    found = prozesse.usage(.2)
    parts = sum(x[2] for x in found["programs"]) + sum(found["others"].values())
    assert abs(parts - found["used"]) < 2**20 and len(found["programs"]) > 20 and any(x[0] == "mAIndory" for x in found["programs"]), found
    # Only a process of this test is made smaller, never all of a name
    child = subprocess.Popen([sys.executable, "-c", "import os, time; x = os.urandom(200 * 2**20); print(1, flush=True); time.sleep(30); print(x[-1])"], stdout=subprocess.PIPE)
    try:
        child.stdout.readline()
        assert prozesse.with_process(child.pid) and prozesse.empty({child.pid}) > 150 * 2**20 and child.poll() is None
    finally:
        child.kill()
        child.wait()
        child.stdout.close()
    # The way for AMD cards, checked with every card this computer has
    for vendor in (0x1002, 0x10de):
        card = prozesse.card(vendor)
        assert card is None or card["name"] and 0 <= card["load"] <= 100 and 0 <= card["used"] <= card["total"] and (card["heat"] is None or 10 < card["heat"] < 110), card
    try:
        heat, total = map(float, subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu,memory.total", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True).stdout.split(","))
    except (OSError, ValueError, subprocess.SubprocessError):
        return
    assert abs(card["heat"] - heat) < 8 and .9 < card["total"] / 2**20 / total < 1.1, (card, heat, total)


def test_tresor():
    from tresor_test import check
    check()


def test_absturz_datei():
    from absturz_test import check
    check()


def test_helfer():
    from helfer_test import check
    check()


def test_zwischenbilder():
    """What the page uploads is encrypted, and a second window does not replace the pictures of the first one."""
    page = (APP / "web" / "index.html").read_text(encoding="utf-8")
    known = re.compile(re.search(r'UPLOAD = re\.compile\(r"(.+?)"\)', (APP / "schutz.py").read_text(encoding="utf-8"))[1])
    names = set(re.findall(r'"([a-z]+[0-9]?\.png)"', page))
    assert len(names) == 8 and all(known.fullmatch(x) for x in names), names
    assert page.count("/api/upload/image") == 1, "sendPicture() alone knows the number of the window"
    with maindory() as k:
        other = k.page.context.new_page()
        other.route("**/*", k.answer)
        other.route_web_socket("**/ws*", lambda ws: None)
        other.goto(k.page.url)
        send = "sendPicture(new Blob(['x']), 'eingabe2.png')"
        assert [k.page.evaluate(send), other.evaluate(send), k.page.evaluate(send)] == ["eingabe2.png", "eingabe2_2.png", "eingabe2.png"]
        assert known.fullmatch("eingabe2_2.png")
        # Two changes at once, in one window and in two
        k.page.evaluate("Promise.all([pageSettings.save('a', 1), pageSettings.save('b', 2)])")
        for x in (k.page, other):
            x.evaluate("both = Promise.all(['c', 'd'].map(y => pageSettings.save(y + (windowNumber.x ??= Math.random()), 3))), 0")
        for x in (k.page, other):
            x.evaluate("both")
        found = k.stored["/userdata/page-settings.json"]
        assert found["a"] == 1 and found["b"] == 2 and len(found) == 6, found
        # A name with "__" inside is no list; this once never ended
        k.page.evaluate("wildcards.save('ab', { ab: ['rot'] })")
        assert k.page.evaluate("document.querySelector('#random').value = '__ab__cd__', drawRandom(2)") == ["rotcd__"] * 2


def test_dateien():
    """Without a browser: model detection, equal version numbers, scripts Windows PowerShell can read."""
    sys.path.insert(0, str(APP))
    from family import detect, trigger
    for key, found in [("txt_fusion.a.lora_A.weight", ("krea2", True)), ("distilled_guidance_layer.x", ("chroma", False)), ("conditioner.embedders.1.model.x", ("SDXL", False)),
                       ("noise_refiner.0.x", ("zimage", False)), ("lora_unet_blocks_3_cross_attn_q_proj.lora_down.weight", ("anima", True)),
                       ("diffusion_model.blocks.0.self_attn.q.lora_A.weight", ("unbekannt", True)), ("irgendwas", ("unbekannt", False))]:
        assert detect({key: {}}) == found, (key, detect({key: {}}))
    for key, shape, found in [("double_blocks.0.img_mlp.0.lora_B.weight", [18432, 32], "flux2klein"), ("single_blocks.0.linear1.lora_B.weight", [27648, 16], "flux2klein"),
                              ("transformer.single_transformer_blocks.0.attn.to_qkv_mlp_proj.lora_B.weight", [27648, 16], "flux2klein"),
                              ("double_blocks.0.img_mod.lin.lora_B.weight", [18432, 16], "FLUX 1 oder 2"), ("double_blocks.0.img_mlp.0.lora_B.weight", [24576, 32], "FLUX 1 oder 2")]:
        assert detect({key: {"shape": shape}}) == (found, True), (key, shape)
    for tags, word in [('{"1_x": {" haru7 ": 1}}', "haru7"), ('{"x": {"rot": 3, "blau": 2}}', ""), ('{"x": {"": 1}}', ""), ("kaputt", ""), ("[]", ""), ('{"x": 1}', "")]:
        assert trigger({"__metadata__": {"ss_tag_frequency": tags}}) == word, tags
    assert trigger({}) == ""

    # A LoRA from fal.ai: other names, the same data, and nothing is overwritten
    import convert as converter
    from convert import Problem, convert, lora_folder, without_text

    def lora(*names, cut=0):
        head = json.dumps({"__metadata__": {"steps": "1000"}, **{x: {"dtype": "U8", "shape": [4], "data_offsets": [i * 4, i * 4 + 4]} for i, x in enumerate(names)}}).encode()
        return (struct.pack("<Q", len(head)) + head + bytes(range(len(names) * 4)))[:-cut or None]
    with tempfile.TemporaryDirectory() as folder:
        source, target = Path(folder, "fal.safetensors"), Path(folder, "neu.safetensors")
        good = ["base_model.model.blocks.0.attn.wk.lora_A.weight", "base_model.model.txtmlp.1.lora_B.weight"]
        source.write_bytes(lora(*good))
        convert(source, target)
        made = target.read_bytes()
        size = struct.unpack("<Q", made[:8])[0]
        head = json.loads(made[8:8 + size])
        assert size % 8 == 0 and made[8 + size:] == bytes(range(8)) and head.pop("__metadata__") == {"steps": "1000"}
        assert [(x, y["data_offsets"]) for x, y in head.items()] == [("diffusion_model.blocks.0.attn.wk.lora_A.weight", [0, 4]), ("diffusion_model.txtmlp.1.lora_B.weight", [4, 8])]
        for content, said in [(lora(*good), "gibt es"), (made, "passt schon"), (lora(*good, cut=1), "unvollständig"), (b"{}", "keine lesbare"), (lora("base_model.model.double_blocks.0.x.lora_A.weight"), "keine Krea-2-LoRA")]:
            source.write_bytes(content)
            if said != "gibt es":
                target = Path(folder, "zwei.safetensors")
            try:
                convert(source, target)
            except Problem as e:
                assert said in str(e), (said, e)
            else:
                assert False, said
        assert sorted(x.name for x in Path(folder).iterdir()) == ["fal.safetensors", "neu.safetensors"] and Path(folder, "neu.safetensors").read_bytes() == made
        assert lora_folder(Path(folder)) == Path(folder, "ComfyUI/models/loras")

        # Without the parts for the prompt: the rest stays the same and closes up; only on request, also for a LoRA that is there already
        loras = lora_folder(Path(folder))
        loras.mkdir(parents=True)
        names = ["base_model.model.txtfusion.projector.lora_A.weight", good[0], good[1], "base_model.model.last.linear.lora_A.weight"]
        source.write_bytes(lora(*names))
        said, answers = [], []

        def start(file, *given):
            said.clear()
            answers[:] = given
            converter.main(folder, str(file))
            assert not answers, answers
            return "\n".join(said)
        measured = converter.text_share
        converter.input, converter.print, converter.text_share = lambda text: answers.pop(0), lambda text: said.append(text), lambda file: 35
        try:
            text = start(source, "Kim", "")
            assert "35 %" in text and "Keine Kopie angelegt" in text and [x.name for x in loras.iterdir()] == ["Kim.safetensors"]
            assert "umwandeln ist nicht nötig" in start(loras / "Kim.safetensors", "j")
            made = (loras / "Kim-ohne-Text.safetensors").read_bytes()
            size = struct.unpack("<Q", made[:8])[0]
            head = json.loads(made[8:8 + size])
            assert head.pop("__metadata__") == {"steps": "1000"} and made[8 + size:] == bytes([4, 5, 6, 7, 12, 13, 14, 15])
            assert [(x, y["data_offsets"]) for x, y in head.items()] == [("diffusion_model.blocks.0.attn.wk.lora_A.weight", [0, 4]), ("diffusion_model.last.linear.lora_A.weight", [4, 8])]
            assert "gibt es schon" in start(loras / "Kim.safetensors") and "keine Textteile" in start(loras / "Kim-ohne-Text.safetensors")
            assert "Kopiere sie in den Ordner" in start(Path(folder, "neu.safetensors"), "")
        finally:
            del converter.input, converter.print
            converter.text_share = measured
        try:
            without_text(loras / "Kim.safetensors", loras / "Kim-ohne-Text.safetensors")
        except Problem:
            pass
        else:
            assert False, "nothing is overwritten"
        Path(folder, "mAIndory.ini").write_text("Modelle=D:\\Größe 1\n", encoding="utf-8-sig")
        assert lora_folder(Path(folder)) == loras, "a second folder changes nothing"

    def read(name):
        return (ROOT / name).read_text(encoding="utf-8-sig")
    versions = [re.search(pattern, read(name))[1] for name, pattern in [
        ("Install-mAIndory.ps1", r"(?m)^\$version = '([\d.]+)'"), ("README.md", r"\*\*([\d.]+)\*\*"), ("README.de.md", r"\*\*([\d.]+)\*\*"), ("CHANGELOG.md", r"## \[([\d.]+)\]"),
        ("app/mAIndory/web/index.html", r'id="version">([\d.]+)<')]]
    assert len(set(versions)) == 1, versions
    assert (ROOT / "app/start.ps1").read_bytes().isascii()
    for name in ("Install-mAIndory.ps1", "app/einstellungen.ps1", "app/helfer/tray.ps1"):
        assert (ROOT / name).read_bytes().startswith(b"\xef\xbb\xbf"), name + " needs a BOM for its umlauts"
    for name in ("Install-mAIndory.ps1", "app/einstellungen.ps1", "app/helfer/tray.ps1", "app/start.ps1"):
        script = f"$e = $null; [void][Management.Automation.Language.Parser]::ParseFile('{ROOT / name}', [ref]$null, [ref]$e); $e.Count"
        assert subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, check=True).stdout.strip() == "0", name


def texts_of(code):
    """The keys of all t("…") and t`…` in a script, also of those inside others."""
    found = {json.loads(x) for x in re.findall(r'\bt\(("(?:[^"\\]|\\.)*")\)', code)}
    for start in re.finditer(r"\bt`", code):
        at, depth, key = start.end(), 0, ""  # depth: of the braces in ${…}
        inner = []  # depths at which a further `…` began
        while inner or depth or code[at] != "`":
            x = code[at]
            if x == "\\":
                key += "" if depth else {"n": "\n"}.get(code[at + 1], code[at + 1])
                at += 2
                continue
            if x == "`":
                inner.pop() if inner and inner[-1] == depth else inner.append(depth)
            elif code.startswith("${", at) and (not depth or inner and inner[-1] == depth):
                key += "" if depth else "{}"
                depth += 1
                at += 1
            elif depth and x in "{}" and not (inner and inner[-1] == depth):
                depth += 1 if x == "{" else -1
            elif not depth:
                key += x
            at += 1
        found.add(key)
    return found


def test_englisch():
    assert texts_of('t("a") t`b ${x ? t`c ${{ y }}` : `d`} e`') == {"a", "b {} e", "c {}"}
    web, german = APP / "web", r"""() => {
      const found = new Set(), check = (x, text) => { if (!x.closest("script, style, #language") && /[äöüßÄÖÜ„]|\b(der|die|das|und|nicht|ist|mit|von|eine?|einen|auf|für|oder|Bild|Bilder|Ordner|Modell|Speichern|Alle)\b/.test(text)) found.add(text.trim()); };
      for (const root of [document.body, ...[...document.querySelectorAll("template")].map(x => x.content)]) {
        const texts = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        while (texts.nextNode()) if (texts.currentNode.parentElement) check(texts.currentNode.parentElement, texts.currentNode.data);
        for (const x of root.querySelectorAll("*")) for (const name of ["title", "aria-label", "placeholder", "alt", "label"]) check(x, x.getAttribute(name) ?? "");
      }
      return [...found]; }"""
    with maindory(locale="en-GB") as k:
        page = k.page
        for name in ("index.html", "editor.html", "gesperrt.html", "listen.js"):
            missing = page.evaluate("all => all.filter(x => !Object.hasOwn(EN, x))", sorted(texts_of((web / name).read_text(encoding="utf-8"))))
            assert not missing, (name, missing)
        assert page.evaluate("[document.documentElement.lang, t`${1} Bilder ${2}`, t('gibt es nicht')]") == ["en", "2 1 pictures", "gibt es nicht"]
        assert k.text("#go") == "Create picture" and [page.get_attribute(x, "href").rsplit("/", 1)[1] for x in ("#missingKrea a", "#helpLinks a")] == ["README.md#models", "README.md"]
        for name in ("settings", "catalog", "maker", "cards", "chat", "explorer", "browser", "setup", "groups", "help", "system", "programs"):
            page.evaluate("name => name === 'programs' ? void openPrograms('ram') : document.getElementById(name + 'Open').click()", name)
            page.wait_for_timeout(300)
            left = page.evaluate(german)
            assert not left, (name, left)
            page.evaluate("document.querySelectorAll('dialog[open]').forEach(x => x.close())")
        cards, names = json.loads((web / "karten.json").read_text(encoding="utf-8")), set()
        for group, all in cards["Anlässe"].items():
            names |= {group, *all, *(y for x in all.values() for y in (*x["Texte"], *x["Motive"]))}
        missing = page.evaluate("all => all.filter(x => !Object.hasOwn(EN, x))", sorted(names | set(cards["Schriften"]) | set(cards["Stile"])))
        assert not missing, missing
        # What is stored stays German, so both languages understand it
        page.click("#makerOpen")
        page.select_option("#maker-sex", label="Woman")
        assert "Woman" in page.evaluate("drawPeople(1)[0].note") and "Frau" in page.evaluate("JSON.stringify(makerChoice())")
        page.click("#makerClose")
        page.click("#catalogOpen")
        page.click("#catalogNew")
        assert k.value("#sceneGroup") == "Own"
        page.fill("#sceneName", "Pier")
        page.fill("#sceneText", "standing on a pier")
        page.click("#sceneForm .primary")
        page.wait_for_selector("#sceneEdit", state="hidden")
        assert [x["group"] for x in page.evaluate("Object.values(ownScenes.all)")] == ["Eigene"]
        page.click("#catalogClose")
        # The choice in the settings counts more than the browser
        page.click("#settingsOpen")
        page.select_option("#language", "de")
        k.wait_text("#go", "Bild erstellen")
        assert page.evaluate("[document.documentElement.lang, localStorage.lang]") == ["de", "de"]
        page.evaluate("localStorage.lang = 'en'")
        k.shut, k.password = True, "abcd"
        page.reload()
        page.fill("#value", "falsch")
        page.click("#go")
        k.wait_text("#info", "password")
        assert k.text("#go") == "Unlock"
        k.shut = False
        page.goto(SITE + "/extensions/mAIndory/editor.html")
        page.wait_for_timeout(500)
        assert not page.evaluate(german), page.evaluate(german)


def run(name):
    start, problem = time.time(), ""
    try:
        globals()["test_" + name]()
    except Exception:
        problem = traceback.format_exc()
    return name, problem, time.time() - start


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    names = sys.argv[1:] or [x[5:] for x in globals() if x.startswith("test_")]
    failed = 0
    with Pool(min(6, len(names))) as pool:
        for name, problem, seconds in pool.imap_unordered(run, names):
            failed += bool(problem)
            print("FEHLER" if problem else "ok    ", name, f"{seconds:.0f} s", problem and "\n" + problem)
    print(f"{len(names) - failed} von {len(names)} Tests ok")
    sys.exit(bool(failed))
