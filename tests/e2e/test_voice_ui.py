"""Browser tests of the Malayalam Voice Studio page. The test server runs the voice worker's stand-in synthesiser
(MIXLUMO_VOICE_FAKE=1, set in tests/conftest.py) with a temporary voice folder."""
import numpy as np
import pytest
import soundfile as sf
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e
ML = "ഇന്ന് നല്ല കാലാവസ്ഥയാണ്, നമുക്ക് പുറത്ത് നടക്കാൻ പോകാം."


def open_voice(page, app_url):
    page.goto(app_url)
    page.click('nav button[data-page="voice"]')
    expect(page.locator("#page-voice h1")).to_have_text("Malayalam Voice Studio")
    expect(page.locator("#vsStatus")).to_contain_text("Test mode")


def test_page_controls_and_tones(page, app_url, errors):
    open_voice(page, app_url)
    assert page.locator("#vsTone option").count() == 19                        # 13 presets + 6 story tones
    expect(page.locator("#vsTone option").first).to_have_text("Neutral · സാധാരണ")
    expect(page.locator("#vsGo")).to_be_disabled()
    expect(page.locator("#vsLic")).to_contain_text("CC-BY-NC")
    expect(page.locator("#vsLic")).to_contain_text("Boson AI")
    page.select_option("#vsTone", "angry")
    expect(page.locator("#vsToneHint")).to_contain_text("Approximate")
    page.select_option("#vsTone", "whisper")
    expect(page.locator("#vsToneHint")).to_contain_text("real whisper")
    assert not errors


def test_tag_insert_and_character_detection(page, app_url):
    open_voice(page, app_url)
    page.fill("#vsScript", "ശരി.")
    page.locator("#vsScript").evaluate("el => el.setSelectionRange(0, 0)")
    page.select_option("#vsTag", "[angry]")
    expect(page.locator("#vsScript")).to_have_value("[angry] ശരി.")
    page.click("#vsExample")
    expect(page.locator('#vsCast select[data-name="രാമേട്ടൻ"]')).to_have_value("builtin-male-adult")
    expect(page.locator('#vsCast select[data-name="voice"]')).to_have_value("builtin-female-young")
    expect(page.locator("#vsGo")).to_be_enabled()


def test_characters_get_a_fitting_voice(page, app_url):
    """Women get female voices, grandparents elderly ones, children the child voice; each a different voice."""
    open_voice(page, app_url)
    page.fill("#vsScript", '\n'.join([
        'സ്ത്രീ: "ഞാൻ വന്നു."', 'മിസിസ് ഗ്രീൻലീസ്: "ശരി."', 'സിസ്റ്റർ: "ഇരിക്കൂ."', 'അച്ഛൻ: "വാ."',
        'മുത്തശ്ശി: "മോനേ."', 'കുട്ടി: "അമ്മേ!"', 'ജഡ്ജി: "നിശബ്ദത."']))
    cast = {n: page.locator(f'#vsCast select[data-name="{n}"]') for n in
            ("സ്ത്രീ", "മിസിസ് ഗ്രീൻലീസ്", "സിസ്റ്റർ", "അച്ഛൻ", "മുത്തശ്ശി", "കുട്ടി", "ജഡ്ജി")}
    expect(cast["സ്ത്രീ"]).to_have_value("builtin-female-adult")
    expect(cast["മിസിസ് ഗ്രീൻലീസ്"]).to_have_value("builtin-female-young")
    expect(cast["സിസ്റ്റർ"]).to_have_value("builtin-female-elder")
    expect(cast["അച്ഛൻ"]).to_have_value("builtin-male-adult")
    expect(cast["മുത്തശ്ശി"]).to_have_value("builtin-female-elder")
    expect(cast["കുട്ടി"]).to_have_value("builtin-child")
    expect(cast["ജഡ്ജി"]).to_have_value("builtin-male-elder")                    # unknown: the next unused voice


def preview_src(page):
    return page.evaluate("PV.audio.src")


def test_listen_live_preview_and_character_listen(page, app_url, errors):
    open_voice(page, app_url)
    page.click("#vsExample")
    page.click("#vsListen")                                                    # narrator voice + tone
    page.wait_for_function("PV.audio.src.includes('.previews')", timeout=60_000)
    first = preview_src(page)
    page.select_option("#vsTone", "sad")                                       # live: changing the tone plays it
    page.wait_for_function(f"PV.audio.src && PV.audio.src !== {first!r}", timeout=60_000)
    second = preview_src(page)
    page.uncheck("#vsLive")
    page.select_option("#vsTone", "happy")                                     # live off: nothing new plays
    page.wait_for_timeout(1500)
    assert preview_src(page) == second
    page.locator('[data-cast-listen="രാമേട്ടൻ"]').click()                       # a character's first line
    page.wait_for_function(f"PV.audio.src !== {second!r}", timeout=60_000)
    assert not errors


def test_learned_voice_can_be_heard_and_tested_with_own_text(page, app_url, tmp_path, errors):
    t = np.arange(24000 * 5) / 24000
    wav = tmp_path / "me.wav"
    sf.write(wav, (0.2 * np.sin(2 * np.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t))).astype(np.float32), 24000)
    open_voice(page, app_url)
    page.set_input_files("#vcFile", str(wav))
    page.fill("#vcName", "Listen voice")
    page.fill("#vcText", '[nervously] സ്ത്രീ: "ഞാൻ വന്നു"')                     # a story line is not a transcript
    page.check("#vcConsent")
    page.click("#vcGo")
    expect(page.locator("#vcProg .alert")).to_contain_text("only the words", timeout=60_000)
    expect(page.locator(".voice-item", has_text="Listen voice")).to_have_count(0)  # nothing half-saved
    page.set_input_files("#vcFile", str(wav))
    page.fill("#vcText", ML)
    page.click("#vcGo")
    item = page.locator(".voice-item", has_text="Listen voice")
    expect(item).to_be_visible(timeout=60_000)
    expect(page.locator("#vcProg")).to_contain_text("stays after restarts")
    page.wait_for_function("PV.audio.src.includes('.previews')", timeout=60_000)   # it plays itself once learned
    expect(item.locator("[data-listen]")).to_be_visible()
    expect(item.locator("[data-rmtone]")).to_have_count(0)                     # the only sample can't be removed
    vid = item.get_attribute("data-id")
    page.select_option("#vtVoice", vid)
    page.select_option("#vtTone", "excited")
    page.fill("#vtText", "ഇത് എന്റെ പുതിയ ശബ്ദമാണ്, 2026-ൽ ഉണ്ടാക്കിയത്.")
    before = preview_src(page)
    page.click("#vtGo")
    page.wait_for_function(f"PV.audio.src !== {before!r}", timeout=60_000)
    page.reload()                                                              # saved for future use
    page.click('nav button[data-page="voice"]')
    expect(page.locator(".voice-item", has_text="Listen voice")).to_be_visible()
    expect(page.locator("#vsVoice")).to_contain_text("Listen voice")
    page.once("dialog", lambda d: d.accept())
    page.locator(".voice-item", has_text="Listen voice").locator("[data-del]").click()
    expect(page.locator(".voice-item", has_text="Listen voice")).to_have_count(0)
    assert not errors


def test_speak_story_play_and_regenerate_a_line(page, app_url, errors):
    open_voice(page, app_url)
    page.fill("#vsScript", 'അവന്റെ പേര് തീപ്പൊരി!\n[angrily] രാമേട്ടൻ: "എന്താടാ ഇത്?"\n[whispers] പക്ഷേ ഇന്നും ഒരു രഹസ്യമുണ്ട്...')
    expect(page.locator('#vsCast select[data-name="രാമേട്ടൻ"]')).to_be_visible()
    page.click("#vsGo")
    expect(page.locator("#vsRes")).to_contain_text("Your Malayalam speech is ready", timeout=90_000)
    lines = page.locator(".vs-line")
    expect(lines).to_have_count(3)
    expect(lines.nth(1)).to_contain_text("Male, adult (deep)")
    expect(lines.nth(1).locator(".badge")).to_have_text("approximate")
    expect(lines.nth(2).locator(".badge")).to_have_text("real tone")          # built-in whisper is real
    expect(page.locator("#vsRes")).to_contain_text("AI-generated speech")
    lines.nth(0).locator(".play").click()
    lines.nth(1).locator("[data-regen]").click()
    expect(page.locator(".toast, #toast")).to_contain_text("Line 2 spoken again", timeout=60_000)
    expect(page.locator(".vs-line")).to_have_count(3)
    assert not errors


def test_english_is_refused_with_a_clear_message(page, app_url):
    open_voice(page, app_url)
    page.fill("#vsScript", "Hello, this is English text.")
    page.click("#vsGo")
    expect(page.locator("#vsProg .alert")).to_contain_text("Malayalam only", timeout=30_000)


def test_add_rename_and_delete_a_voice(page, app_url, tmp_path, errors):
    t = np.arange(24000 * 5) / 24000
    wav = tmp_path / "me.wav"
    sf.write(wav, (0.2 * np.sin(2 * np.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t))).astype(np.float32), 24000)
    open_voice(page, app_url)
    expect(page.locator("#vcGo")).to_be_disabled()
    page.set_input_files("#vcFile", str(wav))
    page.fill("#vcName", "Test voice")
    page.fill("#vcText", ML)
    expect(page.locator("#vcGo")).to_be_disabled()                             # consent first
    page.check("#vcConsent")
    expect(page.locator("#vcGo")).to_be_enabled()
    page.click("#vcGo")
    item = page.locator(".voice-item", has_text="Test voice")
    expect(item).to_be_visible(timeout=60_000)
    expect(page.locator("#vsVoice")).to_contain_text("Test voice")
    page.once("dialog", lambda d: d.accept("Renamed voice"))
    item.locator("[data-rename]").click()
    expect(page.locator(".voice-item", has_text="Renamed voice")).to_be_visible()
    page.once("dialog", lambda d: d.accept())
    page.locator(".voice-item", has_text="Renamed voice").locator("[data-del]").click()
    expect(page.locator(".voice-item", has_text="Renamed voice")).to_have_count(0)
    assert not errors


FAKE_MIC = """() => {
  // a stand-in microphone: a voice-like tone (180 Hz, syllable-rate wobble) as a real MediaStream
  navigator.mediaDevices.getUserMedia = async () => {
    const ac = new AudioContext(), osc = ac.createOscillator(), lfo = ac.createOscillator();
    const g = ac.createGain(), lg = ac.createGain(), dest = ac.createMediaStreamDestination();
    osc.frequency.value = 180; lfo.frequency.value = 4; lg.gain.value = 0.15; g.gain.value = 0.3;
    lfo.connect(lg).connect(g.gain); osc.connect(g); g.connect(dest);
    osc.start(); lfo.start(); return dest.stream;
  };
}"""


def test_emotion_recorder_makes_real_tones(page, app_url, tmp_path, errors):
    """Record a voice's emotions one by one: each gets a written line + tip, is learned as that tone's sample,
    plays back straight away, and the tone then counts as a real tone."""
    t = np.arange(24000 * 5) / 24000
    wav = tmp_path / "me.wav"
    sf.write(wav, (0.2 * np.sin(2 * np.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t))).astype(np.float32), 24000)
    open_voice(page, app_url)
    expect(page.locator("#erList")).to_contain_text("Add your voice first")
    page.set_input_files("#vcFile", str(wav))
    page.fill("#vcName", "Emotion voice")
    page.fill("#vcText", ML)
    page.check("#vcConsent")
    page.click("#vcGo")
    expect(page.locator(".voice-item", has_text="Emotion voice")).to_be_visible(timeout=60_000)
    page.select_option("#erVoice", label="Emotion voice")
    rows = page.locator(".er-row")
    expect(rows).to_have_count(19)
    angry = page.locator('.er-row[data-tone="angry"]')
    expect(angry).to_contain_text("എത്ര തവണ പറഞ്ഞു?")
    expect(angry).to_contain_text("Hard consonants")
    expect(page.locator('.er-row[data-tone="neutral"]')).to_contain_text("✓ real tone")
    expect(page.locator("#erCount")).to_have_text("1 of 19 emotions recorded")
    page.evaluate(FAKE_MIC)
    angry.locator("[data-er-rec]").click()
    expect(angry.locator(".st")).to_contain_text("s", timeout=5_000)
    page.wait_for_timeout(4500)
    angry.locator("[data-er-rec]").click()                                  # stop: it is learned
    expect(page.locator('.er-row[data-tone="angry"]')).to_contain_text("✓ real tone", timeout=60_000)
    expect(page.locator("#erCount")).to_have_text("2 of 19 emotions recorded")
    page.wait_for_function("PV.audio.src.includes('.previews')", timeout=60_000)   # plays the new tone at once
    page.select_option("#vsVoice", label="Emotion voice")
    page.select_option("#vsTone", "angry")
    expect(page.locator("#vsToneHint")).to_contain_text("spoken genuinely")
    page.once("dialog", lambda d: d.accept())
    page.locator(".voice-item", has_text="Emotion voice").locator("[data-del]").click()
    expect(page.locator(".voice-item", has_text="Emotion voice")).to_have_count(0)
    assert not errors


def test_voice_page_on_a_phone(page, app_url):
    page.set_viewport_size({"width": 375, "height": 812})
    open_voice(page, app_url)
    page.click("#vsExample")
    over = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    assert over <= 1, f"voice page overflows by {over}px on a phone"
