**English** · [Deutsch](README.de.md)

# mAIndory

<img src="app/mAIndory/web/logo.webp" alt="mAIndory logo" width="420">

Current version: **0.123.0.3**. Changes are listed in [`CHANGELOG.md`](CHANGELOG.md) (in German).

Create pictures with AI on your own computer, without an account and without a cloud. For Windows, and as a test version for [Debian](#debian-test-version). mAIndory is a simple interface for [ComfyUI](https://github.com/Comfy-Org/ComfyUI) in English and German. The installer sets everything up: ComfyUI, the image models, the page and a desktop icon.

## 🤖 Set it up with your own AI

> [!TIP]
> **Copy the prompt below into ChatGPT, Claude, Gemini or any other AI assistant.**
> It guides you through the whole installation, one step at a time, in your language.

**What you need first**

- A PC with **Windows 10 or 11** (64-bit) and an **NVIDIA graphics card with at least 8 GB of memory**, driver 580 or newer (AMD: [test version](#amd-graphics-cards-test-version))
- 32 GB of RAM recommended
- About 26 GB of free disk space, about 65 GB with all models
- An AI assistant, ideally one that can open web pages (otherwise it will ask you to paste the linked file)

**The prompt** (use the copy button in the top right corner of the box)

```text
You are my patient setup assistant. Help me install mAIndory on my Windows PC.
mAIndory is a simple web interface for ComfyUI that creates and edits pictures with AI on my own computer, without an account and without a cloud. The interface is in English or German.

HOW TO WORK
- First ask which language I prefer, then use it for everything. The installer is in English, the page in English or German (gear, "Sprache / Language").
- Give me one step per message with at most one command block. Wait for my result before you continue.
- Before you start, read this file. It is the source of truth and overrides your own knowledge:
  https://raw.githubusercontent.com/LuckyTriple7/mAIndory/main/README.md
- If you cannot open it, say so and ask me to paste it. Never guess options, folders or menu names.
- Assume I am a beginner: say where to click or type and what I should see afterwards.
- If you can run commands on my PC yourself, show me each command first and wait for my OK. Never confirm the license question of the installer for me.
- Never ask me for passwords or for the recovery key ("Wiederherstellungsschlüssel").
- Ask me before anything that deletes or overwrites files.

FACTS
- It runs on Windows 10 or 11 (64-bit) with an NVIDIA card. AMD cards are a test version, see the README section "AMD graphics cards (test version)". Intel and Mac do not work. For Debian 12 or 13 there is a test version with its own steps: if I use Debian, follow the README section "Debian (test version)" instead of the steps below.
- The installer is Install.cmd in the ZIP file from GitHub. It needs no administrator rights and sets up ComfyUI, the models, the page and a desktop icon. I do not need to install Python, Git or ComfyUI myself.
- The basic download is about 16 GB. An interrupted download continues when Install.cmd is started again.
- The default folder is C:\mAIndory. Cloud folders (OneDrive, Nextcloud, Dropbox) are refused, and so is a folder that already contains other files.
- An existing portable ComfyUI can be used: enter the folder that contains "ComfyUI" and "python_embeded".
- The program runs at 127.0.0.1, port 8188, and is not reachable from the network.
- The models have their own licenses, some with restrictions. The links are in the README.

STEPS
1. Ask me which graphics card I have, which drive has enough space, and whether ComfyUI is already installed.
2. Check the requirements: "nvidia-smi" in PowerShell shows the card, its memory and the driver version (NVIDIA only; for AMD ask me for the model and its memory). Check the free disk space and the RAM. If something does not fit, stop and tell me.
3. Download https://github.com/LuckyTriple7/mAIndory/archive/refs/heads/main.zip and unpack it completely. Do not start the installer from inside the ZIP file.
4. Explain the optional models before I start: Krea 2 Turbo INT8, a more precise version of Krea 2 (12.6 GB), Z-Image-Turbo (10 GB), Chroma1-HD (14 GB), SDXL 1.0 (6.5 GB) and the extras for sharpening photos, finding objects, copying poses and detecting AI pictures (8.2 GB), Gemma 4 for the chat and for describing pictures (7.5 GB) and Wan 2.2 for short videos from pictures or text (18.1 GB). Krea 2 is always installed. I can add the others later by starting Install.cmd again.
5. Start Install.cmd with a double click. If Windows warns me about an unknown file, tell me what the warning means and how to continue ("More info", then "Run anyway").
6. Go through the questions with me: the folder, then the optional models with y (yes) or n (no). The installer then shows the folders, the download size and the free space. Point me to the license links before I answer the last question.
7. Wait until the window says "Done." This can take a long time.
8. Start mAIndory with the desktop icon. The program runs invisibly; the icon next to the clock belongs to it.
9. Make a first picture with me: write a short prompt and click "Create picture" ("Bild erstellen" in German). The first picture takes longer because the models are loaded.
10. Show me how to update: download the new ZIP file, close mAIndory, start Install.cmd and enter the same folder. Pictures, models and settings stay.
11. Explain the backup: my pictures are in the folder "Bilder". If I turn on encryption, I must write down the recovery key, because without it the pictures are lost on another PC.

IF SOMETHING FAILS
- Ask for the last lines of the log first (right-click the icon next to the clock, “Protokoll anzeigen”), then find the cause. Do not suggest random fixes or a reinstall.
- A download stops: start Install.cmd again with the same folder.
- "ComfyUI could not be unpacked": run "winget install 7zip.7zip", then start Install.cmd again.
- A message about CUDA, HIP or the driver: update the driver of the graphics card.
- "Out of memory" ("Speicher voll") or very slow: choose the picture size "Normal" or "Small" ("Klein") and close other programs.

When everything works, give me a short summary: folder, how to start, how to update, how to back up.
```

## Requirements

| | |
|---|---|
| Windows | 10 or 11, 64-bit |
| Graphics card | NVIDIA with at least 8 GB of memory, driver 580 or newer. AMD as a [test version](#amd-graphics-cards-test-version) |
| RAM | 32 GB recommended |
| Free space | about 26 GB, about 65 GB with all models |
| Internet | only for the installation (about 16 GB download) and for **Find source**, **Load from the model page**, **Find trigger words** and the search for a new version when the page is opened |

## Installation

1. Download and unpack one of the two ZIP files: [**main**](https://github.com/LuckyTriple7/mAIndory/archive/refs/heads/main.zip) is stable, [**dev**](https://github.com/LuckyTriple7/mAIndory/archive/refs/heads/dev.zip) has the latest changes and is less tested.
2. Double-click **`Install.cmd`** in the unpacked folder. If Windows warns you about an unknown file: **More info → Run anyway**.
3. Confirm the installation folder and choose additional models. Everything else runs by itself.
4. Start mAIndory with the icon on the desktop.

You do not need administrator rights. If a download stops, start `Install.cmd` again: the installer continues where it left off. Every downloaded model file is verified with a checksum.

Without questions, for example on drive D and with all models:

```powershell
.\Install.cmd -Target D:\mAIndory -KreaInt8 -ZImage -Chroma -SDXL -Extras -Chat -Video -Yes
```

**Language:** The page follows the language of your browser: German if the browser is set to German, otherwise English. You can choose it yourself in the settings (gear at the top right) under **Sprache / Language**. The menu of the helper next to the clock and the converter for LoRAs are still in German only.

### AMD graphics cards (test version)

> [!NOTE]
> On an AMD card with 24 GB the installation and mAIndory worked. But a picture took about four times as long as on an NVIDIA RTX 5070 Laptop. Feedback is welcome.

You need **Windows 11**, the latest AMD driver and ideally a Radeon from the RX 7000 series on with 16 GB of memory or more. Older cards are very slow or fail.

The installation is the same as above. The installer recognizes the AMD card and downloads the right ComfyUI by itself. If you already have the AMD package of ComfyUI, enter the folder that contains `ComfyUI` and `python_embeded` as the installation folder. Leave out the additional models at first (`n`) and create a picture with Krea 2.

`Turbo` in `mAIndory.ini` must stay off. The page of the helper does not show values of the AMD card yet.

### Debian (test version)

> [!NOTE]
> The installer, the start and the interface have been checked on Debian 13, creating pictures with a graphics card has not. Feedback is welcome.

You need Debian 12 or 13 (64-bit) with a desktop, an NVIDIA card with at least 8 GB of memory and about 30 GB of free space.

1. **Check the driver:** `nvidia-smi` in the terminal must show the card and driver **580** or newer. Debian itself often has an older one. In that case follow the [guide by NVIDIA](https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/debian.html).
2. **Install packages:**
   ```sh
   sudo apt install python3 python3-venv libglib2.0-bin
   ```
3. Download one of the ZIP files above, unpack it and start the installer in the unpacked folder, without `sudo`:
   ```sh
   python3 install.py
   ```
4. Open mAIndory with **mAIndory** in the start menu. The text window belongs to the program and must stay open.

The page works best in Chrome, Chromium, Edge or Brave, where it opens in its own window. Firefox lacks **Copy to …** and **Export all …**.

What is different from Windows:

- There is no **encryption** of the pictures yet. The password at start works, but it does not protect the picture files.
- Deleted files go to the trash of the desktop.
- This command in the installation folder converts a LoRA from fal.ai: `sh "LoRA umwandeln.sh" file.safetensors`
- `python3 install.py --help` shows all options, for example for your own folders and additional models. Updating works as on Windows: download the new version and start the installer with the same folder.

### Your own folders for models and pictures

If you want to keep models or pictures somewhere else, for example on a second disk, there are two ways.

**During the installation:** The installer downloads the models straight into the folder you want and writes both paths to `mAIndory.ini`. `-Modelle` is the folder for the models, `-Bilder` the one for the pictures.

```powershell
.\Install.cmd -Target C:\mAIndory -Modelle D:\AI\Models -Bilder D:\Pictures\mAIndory
```

**Later:** In mAIndory, click the **gear** at the top right, change the folders with **Choose folder …**, then **Save** and **Restart now**. If mAIndory does not start, you can also do it by hand: open the file `mAIndory.ini` in the installation folder with an editor, change the path after the `=` and save. The file is always there, and both folders are already filled in:

```ini
; The finished pictures go here.
Bilder=C:\mAIndory\Bilder

; The models are here.
Modelle=C:\mAIndory\ComfyUI\models

; Optional: address of your own SkySend server. Empty means off.
SkySend=

; Where new versions of mAIndory come from: main or dev.
Branch=main

; Save new pictures encrypted: an (on) or aus (off).
Verschlüsselung=aus
```

The names of the entries are German, and so are the values `an` (on) and `aus` (off).

| Entry | Meaning | Default |
|---|---|---|
| `Bilder` | folder for the finished pictures, created if needed | `Bilder` in the installation folder |
| `Modelle` | folder for the models with the subfolders `background_removal`, `checkpoints`, `diffusion_models`, `loras`, `text_encoders`, `upscale_models`, `vae` and `vae_approx` | `ComfyUI\models` in the installation folder |
| `Archiv` | optional, folder for archived pictures, see [Using mAIndory](#using-maindory) | empty, so off |
| `SkySend` | optional, see [Sharing pictures with a link](#sharing-pictures-with-a-link-optional) | empty, so off |
| `Branch` | branch on GitHub used for finding new versions and for the links in the help: `main` (stable) or `dev` (the latest) | the same as the downloaded ZIP file, otherwise `main` |
| `Turbo` | `an` or `aus`: a new accelerator of ComfyUI (`--fast diffusion_graphs`) for Krea 2 and Qwen Image 2.1. It only works on the parts of the model that are entirely in VRAM. Turn it off again if you get crashes or strange pictures | `aus` |
| `GemmaTurbo` | `an` or `aus`: the accelerator of ComfyUI for Gemma 4 in the chat. mAIndory has already crashed with it | `aus` |
| `Verschlüsselung` | encryption, `an` or `aus`, please change it with the gear, see [Encrypting pictures](#encrypting-pictures-optional) | `aus` |

- Changes apply from the next start: end mAIndory and start it again. The archive folder applies immediately when you save it in the settings.
- Folders need complete paths. Spaces and umlauts are allowed, quotation marks are not needed, and entries like `%USERPROFILE%\Pictures\mAIndory` work too.
- In the settings the models folder is called **Second folder for models and LoRAs**. If the field stays empty, only `ComfyUI\models` is used. mAIndory creates a new folder with all subfolders when you save.
- Existing files are not moved by themselves. You can move models and LoRAs out and bring them back one by one in the [overview](#using-maindory). “My pictures” only shows the folder that is set, so copy older pictures there yourself if you need them.
- `ComfyUI\models` is always used as well, so models may be spread over both folders.
- If the file is missing, mAIndory creates it again at the next start. If you move the installation folder, adjust the paths.
- An update leaves `mAIndory.ini` unchanged.

### Models

| Model | What for | Download |
|---|---|---|
| Krea 2 Turbo with Identity Edit and General Edit | always included: pictures from text and from photos | 14 GB |
| Krea 2 Turbo INT8 | more precise version of Krea 2 | 12.6 GB |
| Z-Image-Turbo | pictures from text | 10 GB |
| Chroma1-HD | pictures from text, many styles, slower | 14 GB |
| SDXL 1.0 | older, but there are very many LoRAs for it | 6.5 GB |
| SeedVR2, SAM 3.1, SDPose and AI Image Detector | sharpen old and blurry photos, find things in a picture, copy poses, detect AI pictures | 8.2 GB |
| Gemma 4 E4B | chat and describe pictures | 7.5 GB |
| Wan 2.2 5B | short videos from pictures or text | 18.1 GB |

**FLUX 3 Klein** requires a free account at Hugging Face, so the installer does not download it. It needs three files from the [page of the maker](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/tree/main) in the models folder:

- `diffusion_models`: `flux3-image-klein-int8-convrot.safetensors` (6 GB)
- `text_encoders`: `qwen3vl_4b_int8_convrot.safetensors` (5 GB), renamed to `qwen3vl_4b_fp8_scaled.safetensors`
- `vae`: `flux2-vae.safetensors` (0.3 GB), renamed to `flux2_vae.safetensors`

For **Natural skin texture** in **Enhance face** and for the training pictures with **FLUX 3 Klein Best Practice** there is also a LoRA, at [Civitai](https://civitai.red/models/3044776/flux3-image-klein-natural-facial-skin-texture?modelVersionId=3461312) or [Hugging Face](https://huggingface.co/yang520333/Flux3-image-klein-natural-facial-skin-texture-lora): put `Flux3 image klein Natural facial skin texture_000005000.safetensors` (0.3 GB) into the folder `loras`. The license on the linked page applies to it.

**FLUX.2 Klein 4B** (only 4 steps, pictures from text and from photos) is not downloaded by the installer either. It needs three files in the models folder:

- `diffusion_models`: [`flux-2-klein-4b-fp8.safetensors`](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) (4 GB)
- `text_encoders`: `qwen_3_4b_fp8_mixed.safetensors`, comes with Z-Image-Turbo
- `vae`: [`flux2-vae.safetensors`](https://huggingface.co/Comfy-Org/flux2-dev/tree/main/split_files/vae), renamed to `flux2_vae.safetensors`

The “base” version needs other settings and is not supported.

<a id="trufor"></a>**TruFor** for **Show changed spots** may only be used for nonprofit purposes, so mAIndory does not include it. Create the folder `trufor` in the models folder, unpack the [program](https://github.com/grip-unina/TruFor/archive/ae54475df6f41a491d7615100feb19263dec13f7.zip) (124 MB) and the [weights](https://www.grip.unina.it/download/prog/TruFor/TruFor_weights.zip) (261 MB) into it, and restart mAIndory. The folder then contains `TruFor-ae54475…` and `weights`.

**Krea 2 Turbo INT8** is a more precise version of the included Krea 2: [`krea2_turbo_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/Krea-2/tree/main/diffusion_models) (12.6 GB). The installer downloads it if you want; by hand, the file goes into `diffusion_models`. Everything that works with Krea 2 works with it too.

**Krea 2 Raw** is Krea 2 before it was accelerated. Krea recommends it for training LoRAs, not for making pictures. It still works for comparing: put [`krea2_raw_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/Krea-2/tree/main/diffusion_models) (13.5 GB) into `diffusion_models`. mAIndory then uses 52 steps and CFG 3.5. A picture takes about 13 times as much computing as with Turbo. When editing a picture it is 20 steps and CFG 3, so about five times as much. The developer of Identity Edit recommends this if something should **disappear** from the picture; for everything else Turbo is enough. The pose from a picture, two figures from LoRAs and Rebalance do not work with Raw. LoRAs for Krea 2 can be ticked. Pictures larger than 1 megapixel are not supported.

**Anima Turbo v1.2** (anime and drawings, from text only) needs two files from [Hugging Face](https://huggingface.co/circlestone-labs/Anima/tree/main/split_files): `anima-turbo-v1.2.safetensors` in `diffusion_models` and `qwen_3_06b_base.safetensors` in `text_encoders`, 5.4 GB together. The model may only be used non-commercially. The versions “base” and “aesthetic” are not supported.

## Using mAIndory

mAIndory opens in its own window without an address bar (Chrome or Edge). The program behind it runs invisibly. Its messages are in the log: right-click the icon next to the clock, then **Protokoll anzeigen** (“show log”). Do not close this window with the X, that ends mAIndory. A second click on **Protokoll anzeigen** hides it again. If a start fails, it appears by itself. The icon belongs to the [helper](#helper-for-starting-and-ending-optional), which starts together with mAIndory. If you close the mAIndory window with the X, the browser asks first. After that the program ends by itself after about 10 seconds. A picture that is being made is finished first. Both can be turned off in the settings (**gear**). If the program crashes because the memory of the graphics card is full, it restarts by itself. The first picture takes longer because the models are loaded.

- **Create a picture:** Enter a text and click **Create picture**. While a picture is being made you can queue more jobs. The button then shows how many pictures are still waiting. If there are several pictures, the arrow keys ← and → switch between them, also in the large view. If you do not like the result, **Create again** below the picture makes another one with the same text. **To the trash** puts it away.
- **Waiting list:** Waiting jobs are kept, even if you reload the page or close mAIndory. After reloading they go on by themselves, after a new start or a crash with **Continue**. If mAIndory is locked again by then, it asks for the start password right there. If something goes wrong with a job, it stays in the list as **Not finished** until you try it again with **Continue** or delete it with **Remove**. The list is kept in the browser on your computer. If your pictures are encrypted, so is the list.
- **Preview:** Makes a small test picture to check prompt, style and LoRAs quickly. It is not saved. The large picture is composed differently because of its different size.
- **Scene catalog:** Click **Scene catalog** in the bar at the top. 122 ready-made scenes to tick, from portraits and selfies to jobs, travel and famous places, also with other people and with animals, each with a suitable aspect ratio. At the top you find the model and the LoRAs, which also apply in the form, and who is in the picture. If a character LoRA is ticked, mAIndory fills in its trigger name. Without a LoRA you can use a picture: at **Picture of the figure** click **From “My pictures”** and choose one that was made here from text. mAIndory fills in the matching sentence. If there is still something in the prompt or the scenes of the form, you get a note, and both fields are emptied before the new scenes. Photos cannot be used for this, because they might show a real person. A sharp picture with a large face works best. **Own scene** adds new ones, the pencil changes existing ones, including those that come with mAIndory. Good scenes describe precisely: action, clothes with their material, place, lens and where the light comes from. Words like “masterpiece” or “8k” do nothing with Krea 2. In scenes with several people, a character LoRA may give its face to the others too. Then make another picture or lower the strength of the LoRA a little. The scenes are saved in `ComfyUI\user\default\scene-catalog.json`.
- **Create a character:** Click **Characters** in the bar at the top. The builder makes new figures from features: gender, age, origin, skin tone, build, size, hair, beard, eyes, face, expression, clothes and special features such as freckles or glasses. Whatever is set to **Random** is rolled anew for every run, matching origin and age. If you choose an origin, mAIndory fills in what is typical there: skin tone, hair color, hair texture and eyes. From the age of 60 the hair turns gray, and an afro brings curly hair with it. What was filled in by itself is shown in blue. What you chose yourself stays, and you can change everything. The background is neutral. **Runs** sets how many different people are made, 50 at most. Below every picture you can see what was rolled. The model and the LoRAs are at the top of the builder and also apply in the form. The tags above the selection filter them. If a LoRA needs trigger words, put them into the field **Trigger words**: they go before the prompt. Known words of the ticked LoRAs are listed below it, a click inserts them. **Scenes** has the same field. **Save** remembers all features, the model, the LoRAs, the trigger words and the runs under a name; the last selection stays anyway. With the clothes set to **Underwear**, a man wears plain briefs and a woman a bra and briefs, so you can see the build. It never comes up at random. You can also tick the LoRA of a person. Then the face comes from it, and all runs look alike. The picture size is the one from the form. The texts are written for Krea 2. **Put this text into the form** takes over the shown text so you can change it. All features are stored in the picture, including the rolled ones: in **My pictures** the details show the line **Character**, and **Adjust character** opens the builder with exactly this person, for example for a different hairstyle. With the seed of the picture the person will look similar, but not exactly the same. If you like a figure, go on with its portrait: open it in **My pictures**, then **Make training pictures for LoRA**, or **Change whole picture** with the scene catalog.
- **Design cards:** Click **Cards** in the bar at the top. It makes greetings and invitations with lettering in the picture, for example for WhatsApp. There are 56 occasions, from New Year, Easter and Christmas to birthdays, weddings and starting school, get well soon and condolence, each with matching words, motifs and lettering. You can change everything: your own words, a second line such as “Dear Grandma”, lettering, style, position of the lettering and aspect ratio. Whatever is set to **Random** differs from card to card. **Loss of a pet** shows your animal on its way over the Rainbow Bridge: choose it at **Motif** and describe its look at **Anything else?**. **Own occasion** is for everything that is missing. The defaults are portrait 9:16 and 0.5 megapixels, regardless of the form. Cards are made without LoRAs. Short words work best. Check every letter before you send a card, and save it with **Save as JPG**, then it contains no prompt.
- **Scenes:** One description at the top, and under **Scenes** (unfold it) one scene per line. Every line makes its own picture. Lists of scenes can be saved. With `[9:16]` at the start a line gets its own aspect ratio. With **Every scene with its own seed** the pictures differ more; without the tick all scenes start with the same seed.
- **Vary at random:** Unfold it, click a feature such as **Hair** or a place and change the list as you like, for example “Hair: blond, brown, red”. Every picture gets a different option from every line. Which one it was is shown below the picture.
- **Wildcards:** Under **Vary at random**, **Load wildcard file** loads ready-made word lists, for example from Civitai, as `.txt` or `.zip`. Loaded files stay in mAIndory permanently, even after a restart. The original on the disk is no longer needed, and a ZIP file does not have to be unpacked. **Rename** gives them a name of your own. Below the selection you see all lines of the chosen list. Tick ready-made descriptions and click **Add as scenes**: every line becomes a picture of its own and can still be changed. The prompt at the top then only says who is in the picture. For word lists such as colors or places, **Draw at random** gives every picture a different line. If a line names a LoRA (`<lora:name:0.8>`), mAIndory adds it for this picture only, if it is installed and fits the model. A named model is only displayed. With Krea 2, weights as in `(rust:1.2)` are dropped, the word stays. Files loaded before version 0.14 no longer contain LoRA details and must be loaded again for that. Lists may contain choices such as `{red|blue}` and other lists (`__name__`). Files in `.yaml` format do not work.
- **Take the pose from a picture (Krea 2 only):** Choose a template from your computer or with **From “My pictures”**. Or open a picture in **My pictures** and click **Use pose**. mAIndory draws a stick figure without a face from it, and only that goes to the image model. The person in the new picture comes from the text. If the field is missing, start `Install.cmd` again.
- **Style:** Photo, black and white, oil painting, anime and more. The choice adds a matching English description to the prompt, the text field stays unchanged. If a picture is selected, its style is changed, and the text field may then stay empty.
- **Refine and translate prompts:** A language model on your own computer writes out the text or translates it into English. The written text starts with the picture as a whole, then come the main subject, the background and finally the light.
- **Chat:** Click **Chat** in the bar at the top. There Gemma 4 by Google answers questions, translates, shortens or writes prompts. With **Attach picture** you can talk about a picture from **My pictures**. **Use as prompt** puts an answer into the form. **Write prompt** turns a few keywords into a detailed English prompt and puts it straight into the form, `/prompt` in front of the keywords does the same. To change something, open the chat again, write for example “at night” and click **Write prompt** once more. If several versions of Gemma 4 are installed, **Model** switches between them, or `/model e4b` in the text field. With **Think first** Gemma works through a tricky question step by step before answering, which takes longer. The model stays loaded while the window is open; only then does it make room for the image model. If pictures are being made, the chat waits until they are done. Every chat is saved and can be opened again, continued or deleted under **Saved chats**, also all at once. **Delete** below an answer only removes this answer and its question. **Export** saves the chat as a Markdown file. In very long conversations the beginning no longer counts. Chats about a private picture are hidden by **Alt+P** as well. The file `chats.json` is not encrypted. Everything stays on your own computer.
- **Describe a picture:** Click **Describe picture** in the opened picture, choose length and language and start. You can change the text, copy it or use it as the prompt. If a real person might be visible, face and body are not mentioned.
- **Change the language model:** Both need Gemma 4 from the installer. If there are several files `gemma4_…` in the folder `text_encoders`, for example [Gemma 4 12B](https://huggingface.co/Comfy-Org/gemma-4), you can choose one in the settings.
- **Edit a photo or picture:** Choose a picture from your computer or with **From “My pictures”**. Or open a picture in **My pictures** and click **Change whole picture**. Then describe what should change, for example “Put trees on the meadow”. With Krea 2 and FLUX you can also choose another aspect ratio, the model then fills in the edges. **Restore photo** enters a ready-made text for old or blurry photos. The model repaints the photo, so faces may differ slightly. If a character LoRA is still ticked (tag “Character” or a trigger name), mAIndory asks when you choose the picture whether it should be unticked.
- **Rate models and LoRAs:** The sign next to **Model** changes with every click: ★ good, ? still to test, ✕ sort out, ☆ no rating. It is shown on the right in the open list, ★ moves to the top and ✕ to the bottom. You can also change it in the overview **View models and LoRAs**, where a click on ✕ shows only these models. For LoRAs the same sign is below the name. Their list is only sorted anew after you close the overview or the next time it loads, so nothing moves while you click. The rating is just a note, it does not delete or move anything. A green ✓ marks the official models, which mAIndory recognizes by their file names. Without ✓ it is a modified model.
- **View models and LoRAs:** The button next to **Model** opens an overview: all models on the left, the LoRAs that fit the chosen model on the right. A click on the left chooses the model, a click on the right ticks or unticks a LoRA. The picture shown is your newest one made with it, a favorite comes first. For the LoRAs only pictures made with the chosen model count. A double click on a LoRA shows all these pictures, a click on one of them shows it large. Both sides have their own search field. The search on the right also shows matches for other models below; a click on one of them chooses the matching model too. **Close** leads back to the prompt. The video model Wan 2.2 is listed on the left under **Video**, a click on it opens **Video from text**. The pencil changes name, tags and source, the trash can moves the file to the recycle bin of Windows. If a second models folder is set, the arrow to the right moves the file there and the arrow to the left brings it back. It stays usable, but takes longer to load from a slow disk. LoRAs whose model is not installed are listed at the bottom left under **Model missing**. Models and LoRAs for Pony, Illustrious and NoobAI get groups of their own if Civitai or the file name gives them away.
- **What fits which model:** The “i” next to **Sampler** and **Scheduler** opens a table for the chosen model: what fits well, what takes longer and what you should rather avoid.
- **Compare values:** Under **Exact values** choose steps, sampler or scheduler. mAIndory makes one picture per value, everything else stays the same. The button **Remember … as default** below the picture keeps the best value.
- **Presets:** Click **Save** at the very top and enter a name. A preset keeps prompt, scenes, features to vary, model, LoRAs with their strength, the two figures with their arrangement, style, aspect ratio, number and exact values. The seed is only included if **Keep seed** is ticked. Pictures are not included. Without the tick at **Save prompt and scenes too** the preset works for every prompt. **Edit** opens a window for changing, renaming, copying and deleting without loading the preset. **Copy** creates a new preset with the values currently in the window, the old one stays unchanged. With **Categories** you can group presets: create a category, tick the presets in it, save. A click on **Preset** then shows only the categories first, a click on a category its presets. Every preset is in one category at most, all others are under **Without category**. You can also start from a finished picture: in **My pictures** click **Put settings into the form** and then save.
- **Recommended values of a model:** Click the pencil next to **Model**. At the bottom you can enter sampler, scheduler and steps, for some models also CFG. **Load from the model page** reads them from the description at Civitai or Hugging Face and shows the passage. Not every page names such values. If there is a range such as 20 to 30 steps, mAIndory takes the middle. **Apply** puts the values into the form.
- **Your own default per model:** Under **Exact values** the star next to steps, CFG, sampler and scheduler remembers the current value for the chosen model. From then on the model always starts with it. Another click restores the default of mAIndory.
- **LoRAs:** Copy the files into the subfolder `loras` of the models folder and click **Reset**. If some are ticked, the ✕ next to the heading unticks all of them at once. You can choose the name, tags and link to the source freely. A **short description** appears when you point the mouse at the name; models have it too. If a LoRA needs a trigger name, enter it with the pencil: in the prompt you then just use its name from the list, and mAIndory replaces it with the trigger name. Below there is room for any number of **trigger words**, one per line. LoRAs with known trigger words have an **i** next to them: it shows them, and a click on a word puts it into the prompt. mAIndory reads them from the file if they are stated clearly there. **Find trigger words** asks Civitai; only the checksum is sent. **Find source** asks Civitai for the matching page when you click it; again only the checksum of the file is sent. It is displayed and saved even if Civitai finds nothing. This also works for models. You can compare different strengths directly. The list can be searched and folded up.
- **Two figures in one picture:** Choose two figures below the LoRAs and use their names in the prompt, for example “Anna and Ben walk hand in hand through the forest”. Otherwise two LoRAs at once often give both the same face. There are two ways around this, which you choose under **More settings** at **How the picture is made**:
  - **With both LoRAs, each in its own area** (Krea 2 only): Two jointed dolls stand on a small stage. Dragging a figure moves it, dragging the purple knob turns it, until it lies down or looks to the side, for example. The slider **Distance** brings it closer or pushes it farther away, the closer one is in front. What the two are doing is written in the prompt. You can also take the positions from a picture with two people; face and clothes are not read. Under **Pose of the dolls** you set whether the model follows them exactly (takes longer) or only gets the pose described. Arrangements can be saved under a name. The strength can be set for each figure, mAIndory remembers it. If colorful dots appear, use a little less, for example 0.9. Clothes that concern only one figure go into its own field under **More settings**.
  - **From two single pictures, without LoRA:** mAIndory makes one single picture of each figure and then puts both together. This also works with FLUX and Qwen Image 2.1.

  If the first way is missing, start the installer again and then restart mAIndory. If the LoRAs with figures have a tag of their own, you can limit the selection to it in the settings.
- **Paste ready-made prompts:** If a copied prompt also contains a model, LoRAs or values, a window shows what is in it. Tick what should go into the form, or apply nothing. If a file has a different name here than in the prompt, choose the right one there. mAIndory remembers it.
- **Cut out person:** In the opened picture under **My pictures**, cuts out the foreground and puts it on a light gray background, for example as a template for new scenes. Face and pose stay exactly the same. If the button is missing, start `Install.cmd` again, it then downloads the model needed.
- **Cut out face:** If you like a face, this button in the opened picture under **My pictures** cuts out only the head with a bit of the neck and puts it on a light gray background. It is not repainted, every pixel stays as in the original. The result is a picture of its own in **My pictures**, where you can use it for new pictures with **Change whole picture** or in the **Scene catalog** as **Picture of the figure**. If there are several people, mAIndory takes the largest head. The larger the face in the original, the better the template. If the button is missing, one of the models for **Cut out person** or for searching in **Change area** is missing.
- **Tools:** Choose pictures at the top, then click the tool below. **From “My pictures”** shows your own pictures with their folders, you can also choose files from the disk. Or drag them with the mouse from the overview **My pictures** onto **Tools**, also onto the button in the bar at the top, ticked ones all together. More are added until a tool has run, then the selection starts anew. Results from your own pictures go to **My pictures**, into the folder of the original. Results from files on the disk go to the “Downloads” folder, but enlarged and enhanced ones always go to **My pictures**. In **My pictures** the button **Tools** does the same, in the opened picture or with several ticked ones.
- **Enlarge (under Tools):** Also several pictures one after the other. 1.5 to 4 times the size in half steps, or the same size and just sharper. The method **Thorough** (SeedVR2) also brings out details from old and blurry photos and stays closer to the original than **Restore photo**. It guesses missing details. In **My pictures** you can start it right from the opened picture.
- **Enhance face (under Tools):** Improves selfies and other photos, also from the disk and several one after the other. It needs no prompt, all changes are there to choose from and can be combined: smooth skin or natural skin texture, remove blemishes, wrinkles and dark circles, whiter teeth, skin tone, age in steps of 5 years, smile, slimmer face, eye color, beard, glasses, headwear, hair color, hairstyle, make-up, light and background. **Ready-made looks** set several of them at once.
  - **Only the face** finds the largest head, changes only this part and puts it back with a soft edge. The rest of the photo stays unchanged. **Whole photo** repaints everything, with 2 megapixels at most. This is needed for light and background.
  - Up to four **variants** to choose from, a slider shows before and after. The original is kept, the results are in **My pictures**.
  - You can choose the **model**. Krea 2 uses the LoRA **General Edit V2** for this, which carries out specific changes better. If it is missing, start `Install.cmd` again (0.9 GB). FLUX 3 uses a LoRA of its own for **Natural skin texture**, if it is installed. LoRAs from your own list and modified models stay locked for photos.
  - The more changes at once, the less the person looks like themselves. Only for photos of adults who agree to it. “Younger” always stays adult.
- **View a picture large:** A click on a finished or opened picture, or on the double arrow in **My pictures**, shows it across the whole page, another click in full resolution. Esc closes it. Ctrl+click opens it in a new tab.
- **Compare two pictures:** Tick two pictures in **My pictures** and click **Compare**. They are shown large side by side. A click shows both in full resolution at the same spot. **Compare with slider** puts them on top of each other, you can move the border below or right in the picture, and **Move automatically** lets it wander slowly back and forth. It works the same way in the **Explorer**: select two pictures, also one in each column, and click **Compare** or press **V**. The older one is then on the left as **Before**, **Swap sides** turns this around.
- **Crop, shrink (under Tools):** Square, 9:16 for the phone, other formats or a freely drawn frame. Move the frame with the mouse or the arrow keys. For e-mails, **Whole picture** with 1600 pixels and JPG is enough.
- **Adjust picture (under Tools):** Eight sliders with a preview: brightness, contrast, saturation, color warmth, sharpen, smooth, film grain and dark edges. The browser does this alone, without AI and graphics card. The settings apply to all chosen pictures, the originals stay. JPGs stay JPGs, everything else becomes a PNG. **Put into “My pictures”** puts the result there instead of into the “Downloads” folder, always as a PNG.
- **Convert (under Tools):** Convert any pictures to JPG, PNG or WebP, also several at once. To pass on your own pictures, use **Save as JPG** directly, or **As JPG** for ticked pictures. The new files go to the “Downloads” folder, without the prompt and the location of the shot.
- **Profile picture from selfie (under Tools):** Turns a photo into a drawn profile picture, for example for WhatsApp. mAIndory looks for the largest face, takes head and shoulders and paints them anew: as 3D animated film, comic, anime, oil painting, watercolor, pencil drawing or pixel art. You also choose the background, up to 4 variants and the shape **Round with ring**, **Round** or **Square**. With Krea 2, **Similarity** decides whether the style comes through more (left) or the picture stays closer to the photo (right), 1 is recommended. Round pictures are transparent outside the circle. Many services cut profile pictures round themselves, **Square** fits there. The result is in **My pictures**.
- **Remove background (under Tools):** The person or object stays, the rest becomes transparent. The result is a PNG.
- **Insert background (under Tools):** Puts a person or object in front of another photo, for example your selfie in front of a forest. First choose the picture with the person, then the background, and click **Cut out**. Then move the person with the mouse or the arrow keys, set size, brightness, color warmth and soft edges, and save. A PNG that is cut out already comes to the front by itself. Nothing is painted anew, so the face stays exactly the same, but so do shadows and the direction of the light. Photos with similar light fit best.
- **Collage (under Tools):** Puts several pictures into a grid, with captions if you like. **Fill in differences** writes below pictures from mAIndory how they differ, for example sampler or steps.
- **Read prompt (under Tools):** Shows the prompt and values from a picture file, also from ComfyUI, Automatic1111 and Civitai, and puts them into the form. Many websites and messengers remove the prompt, then there is nothing left in it.
- **Detect AI picture (under Tools):** Estimates whether pictures were made with AI, also several at once. It runs on the processor of your PC, and the pictures are not stored anywhere. The number is an estimate, not a proof. In a small test it recognized 3 of 3 edited pictures from FLUX 3 Klein and 15 of 20 from FLUX.1 dev, and none of 20 real photos was flagged. If only one spot of a photo was changed, it often misses that. The button appears once the extras of the installer are there.
- **Show changed spots (under Tools):** Colors red where a photo was probably changed afterwards, for example with **Change area**. It runs on the processor and takes 10 to 20 seconds per picture; nothing is stored. In a test with 10 imitated changes, the strongest point of the map was in the right spot 9 times. Unchanged photos sometimes have red spots, too, and for pictures made entirely with AI the map says nothing. The button appears once [TruFor](#trufor) is there.
- **Take over details from a picture:** If a picture contains a saved prompt, a window shows what is in it. Tick what should go into the form, and change prompt, model, LoRAs or values first if needed. **Apply nothing** leaves the form as it is. The window appears when you choose a file at **Edit a photo or picture**, at **Change whole picture**, at **Put settings into the form** and under Tools at **Read prompt**. LoRAs stay locked for photos.
- **Add pictures:** Copies PNG, JPG and WebP files from the disk to **My pictures**, into the folder that is currently open. The originals stay where they are. Pictures from mAIndory keep their prompt and settings. All others count as photos, including AI pictures from other sites.
- **Copy to …:** Puts an opened picture or several ticked ones from **My pictures** into a folder of your choice, always unencrypted and with the prompt in the file. Existing files are not overwritten. The browser does not allow this directly on the desktop or in “Documents”, but it does in a subfolder there.
- **Two figures into one picture (Krea 2, FLUX and Qwen Image 2.1):** Tick two pictures in **My pictures** and click **Use both as template**, the one ticked first is picture 1. In the form you can swap them: drag one picture onto the other with the mouse. One by one it works in the opened picture with **Change whole picture** and **Use as second picture**. The text says what both are doing, for example “Both walk hand in hand through the forest”. This only works with pictures that were made here from text, not with photos.
- **My pictures:** Filter by model, LoRA, date, text, training pictures and favorites, send, delete (recycle bin of Windows), put settings into the form, edit whole pictures and change single areas. If a picture is ticked, **All** in the bar at the bottom adds the others that the filter currently shows.
- **Change area:** Paint over the spot or enter a word, for example “jacket”, and click **Mark**. Then describe what should be there. For cut-out pictures the original must still be in **My pictures**. For pictures from Krea 2 there are two methods: **Fast** and **Thorough**. **Thorough** blends the change in better, but takes about three times as long. For it, describe the whole finished picture, not just the spot.
- **Extend picture (Krea 2):** Paints something on at one or more sides, for example more landscape or a head that was cut off. Click **Extend picture** in the opened picture, choose sides and width and describe the whole new picture. Larger than 4 megapixels is not possible. **Whole figure from head to toe** turns a portrait into a full-body picture: the portrait goes in at the top, reduced in size, and the body is painted below. What the person wears there is in the text field and can be changed. This option needs SAM 3.1. Extending only works with pictures that were made here from text. If the button is missing, start the installer again and then restart mAIndory.
- **Make a video of it:** In the opened picture under **My pictures**, choose one of 20 motions or describe your own, plus camera and level. **Preview** makes 2 seconds in small, **Final** 5 seconds in large. On an RTX 5070 Laptop (8 GB) this takes about 2 and 12 minutes. **Faster, but more mistakes** shortens the large level to about 6½ minutes. Calm motions work best, gestures with the hands often go wrong. The videos have no sound, are kept as MP4 in **My pictures** and are encrypted like pictures. This only works with pictures that were made here from text. If the button is missing, start the installer again, add Wan 2.2 and restart mAIndory.
- **Video from text:** Write in the form what should be seen and what happens, then click **Video** next to **Create picture**. Choose landscape or portrait, a motion if it is not in the text yet, camera and level. The text is always translated into English for this, because Wan hardly follows German. The style of the form applies too, but model, LoRAs, scenes and photos do not. The times are roughly those of **Make a video of it**, they have not been measured for videos from text.
- **Similarity to the picture (Krea 2):** The slider appears when a photo or picture is chosen and goes in quarter steps from 1 (loose) to 4 (very strong). 2 is normal, 3 is what used to be “Strong”. From 2.5 on, pose and framing also stay close to the picture, so stay below that for a new pose. Values above 3 are for experimenting. If the person appears twice, move the slider a little to the left.
- **Recompute only the changed part (Krea 2):** This tick is under **Similarity to the picture** when a photo or picture is chosen. After the first steps mAIndory finds the spot that changes and only computes that. This is faster, and the rest stays unchanged. If the change affects almost the whole picture, it is made completely anew as usual. It does not work with two pictures.
- **Keep what is unchanged from the original (Krea 2):** When editing, Krea 2 paints the whole picture anew, even the parts that should stay the same. With this tick the pixels of the original come back there, with a soft transition. It appears from a similarity of 2.5, because below that the picture moves. In two trials 53 and 94 % of the picture came from the original. Leave the tick out for a new style or new light. It does not work with two pictures, another format or **Recompute only the changed part**.
- **More variety between the pictures (Krea 2):** If several pictures look too similar, this tick makes faces, clothes and framing more diverse. In return, the picture follows the prompt less closely. It only applies to pictures from text, also for two figures with both LoRAs. It does not work together with a photo, a pose or two single pictures.
- **Trash in My pictures:** The trash can on a picture hides it immediately, without asking. **Undo** is then shown at the bottom for ten seconds, Ctrl+Z works too. The file stays in the pictures folder. Under **Trash** the arrow brings a picture back, the trash can deletes the file after asking, **Empty trash** deletes all of them. Deleted files are then still in the recycle bin of Windows.
- **Archive:** For pictures that are too good for the trash but clutter up “My pictures”. First choose an **archive folder** in the settings and save, it may be on another drive. After that **To the archive** (key **I**) moves the opened picture or all ticked ones there, in the Explorer also by dragging them onto **Archive**. Under **Archive** you can view and search them and use **Bring back**; folder and favorite are kept. mAIndory only reads the archive when you open it. On Windows every picture there is encrypted, even if encryption is otherwise off. This needs a [key](#encrypting-pictures-optional) once, and **Decrypt all pictures** leaves the archive out. To change an area, extend the picture or cut something out, bring the picture back first. This also applies if an old original is in the archive and you want to repeat a change to it. The archive folder belongs in your backup.
- **Comment:** You can enter a note of your own in the opened picture. It is stored in the picture file, encrypted as well if the picture is, and the search in **My pictures** finds it. This only works for PNG pictures. If you pass on the original file, you pass on the comment too; it is not in JPG copies and training pictures.
- **Remove LoRA that does not match:** If an older picture names a LoRA made for another model, the opened picture says “no effect” next to it. The button below removes the entry from the picture file. The picture itself, the prompt and all other details stay the same.
- **Folders in My pictures:** Click **New folder**, tick pictures and choose **Put into folder** at the bottom. If a folder is open, **New subfolder** creates more in it, and **Move folder** puts it into another one. A folder also shows the pictures of its subfolders, **Without subfolder** only those not sorted yet. A double click on a folder makes it the start: it turns blue, and **My pictures** always opens with it. You can change the order of the folders with the mouse: click, hold and drag to the place you want, or with **Ctrl+←** and **Ctrl+→**. It is saved. The Explorer shows the folders from A to Z, there you can switch to your own order at the top. In lists to choose from, for example when moving pictures, folders are always sorted by name. New folders go to the end. If a folder is open, **Color** gives it a color of its own, **No color** removes it. In the opened picture, use the selection next to **Favorite**. The folders only exist in mAIndory, on the disk all pictures stay together in the pictures folder. If a folder is deleted, its pictures are kept; those of a subfolder are then in the folder above. The assignment is saved in `ComfyUI\user\default\picture-folders.json`, not in the pictures.
- **Explorer for My pictures:** It is in the bar at the top and shows two columns side by side, each with a folder tree and pictures. In narrow windows there is one column, you switch at the top. A click selects a picture, with **Ctrl** you add single ones, with **Shift** all up to there. Drag selected pictures onto a folder in the tree or into the other column, a double click shows one large. **Show as a list with date** switches to a list: a small picture first, then date and time it was made, model, LoRAs and the beginning of the prompt; favorites have a star. The slider **Picture size** applies to both views. There a click on the small picture is enough to show it large; you select in the line next to it. In the large view **←** and **→** page through, **Del** puts the picture into the trash and shows the next one, **Ctrl+Z** brings it back. If a file has no time in its name, for example an added photo, the date of the file is shown. The pictures are grouped by day, a click on the day selects all its pictures, **Ctrl** adds further days. You can reverse the order at the top. Every column has a search field, **Filter** next to it shows model, LoRA, training pictures and favorites. **Select all** then only takes what is visible. You can drag a folder into another one in the same way, its pictures and subfolders come along; dragged onto **All** it is at the top level again. Unlike in the overview, a folder here only shows and counts the pictures directly in it. **Undo** takes back moving and renaming step by step while the Explorer is open; after deleting a folder only later steps.
- **Private folders:** Click a folder in the Explorer and choose **Private**, it gets a lock. This also applies to all subfolders. **Alt+P** hides private folders and their pictures everywhere in mAIndory, also under **All**, in the trash, in the search, as the preview of a LoRA and in the form. **Alt+P** again shows them and first asks for the start password, if one is set. The state is kept after a restart, the settings show it. **Export all …** leaves hidden folders out. This only protects against glances: the pictures are still in the pictures folder on the disk, encryption helps against that.
- **Private LoRAs, models and presets:** Tick **Private** with the pencil next to a LoRA or a model, and for presets under **Edit**. **Alt+P** removes them from all lists together with the private folders. Pictures made with them then say “Private LoRA” or “Private model”. A whole category of presets can be private too, the tick is under **Categories**. Then it disappears with its name and all presets in it, including those added later. If you delete it, its presets stay and are each marked as private. If a private preset is loaded, its text disappears too and comes back when you show private things again. One model always stays visible. The name mAIndory at the top is purple and turns pink while private things are hidden. Other texts in the form, the prompt of visible pictures and saved characters stay visible.
- **Export all pictures:** Click **Export all …** at the top of the Explorer and choose a folder, for example on an external disk. mAIndory creates the folders from **My pictures** there as real Windows folders and copies all pictures into them, unencrypted and with the prompt in the file. Pictures without a folder go directly into the chosen folder, trash and archive are left out. The next time, only new and changed pictures are added to the same folder. Nothing is overwritten or deleted there: a changed picture gets a number, one that was moved in the meantime is in both folders afterwards. The browser does not allow this directly on the desktop or in “Documents”, but it does in a subfolder there. **Add pictures** brings the pictures back. Favorites, presets and settings are not included.
- **Training pictures for your own LoRA:** Tick pictures under **My pictures** and choose **As training pictures**. mAIndory puts copies and a text file for every picture under `Training` in the pictures folder, without the saved prompt in the picture file. Next to it is everything as a ZIP file. The training itself is done by another program or an online service, see [Your own LoRA from one picture](#your-own-lora-from-one-picture).

The bar at the top stays in place when you scroll and jumps to the sections. The magnifying glass next to it or **Ctrl+K** opens the **quick search**: type a few letters, choose with the arrow keys, jump there with Enter. It knows all sections of the form, the tools, the windows and the settings, also under other names. What is currently hidden or locked is not listed.

You can also use the keyboard:

| Key | Effect |
|---|---|
| **Ctrl+K** | quick search |
| **Alt+1** | up to the prompt |
| **Alt+2** | model |
| **Alt+3** | aspect ratio |
| **Alt+4** | LoRAs |
| **Alt+T**, **Alt+5** | Tools |
| **Alt+M** | My pictures |
| **Alt+7** | scene catalog |
| **Alt+8** | create a character |
| **Alt+9** | design cards |
| **Alt+C** | chat |
| **Alt+E** | Explorer for **My pictures** |
| **Alt+P** | hide and show private folders, LoRAs, models and presets |
| **Ctrl+Enter** | create picture (in the form) |
| **Alt+R** | reset, empties the whole form (asks first if something is in it) |
| **←**, **→** | in the opened picture: newer, older |
| **Del** | opened picture or ticked pictures to the trash of **My pictures**, without asking |
| **Shift+Del** | delete the same pictures (recycle bin of Windows) |
| **I** | opened picture or ticked pictures to the archive, also in the Explorer |
| **Ctrl+Z** | bring back what was put away last |
| **O**, **S**, **J**, **T**, **K**, **L** | opened picture or ticked pictures: folder, send, JPG, Tools, copy, create link |
| **F**, **E**, **B**, **A**, **W** | in the opened picture: favorite, settings into the form, change whole picture, change area, extend picture |
| **V** | in the opened picture: make a video of it |
| **P**, **G**, **H**, **C** | in the opened picture: cut out person, cut out face, use pose, adjust character |
| **2**, **4** | in the opened picture: enlarge 2× or 4× |
| **Ctrl+A**, **V**, **Esc** | with ticked pictures: select all, compare two, clear the selection |
| **F2**, **F6**, **F7** | in the Explorer: rename folder, move pictures to the other column, new folder |

If the cursor is in a text field, the letters just type as usual. In the trash of **My pictures**, **Del** deletes after asking. The key that belongs to a button is also shown in the hint when you point the mouse at it.

The gear at the top right opens the settings: language, folders, encryption and password. **Model at start** sets what mAIndory begins with when it opens, when the page is reloaded and after **Reset**. The question mark opens the help with the version, keyboard shortcuts and tips. **System info** there shows the graphics card, driver, processor and memory, and how much space pictures, models, LoRAs and the program take up. Next to it you can switch between light and dark view. Without a choice the setting of Windows applies.

Below the picture, **Load and memory** shows load and temperature when unfolded. Warnings are shown beside it even while it is folded. If the RAM is more than 90 % full, its bar turns red, above 95 % it blinks. The temperature of the graphics card turns red above 80 °C and blinks from 85 °C. The CPU value comes from the sensor that Windows provides without administrator rights. It sits near the CPU, the core is warmer. If there is no sensor, the value is missing. A click on **RAM** or **CPU** shows all programs with their share, also those of Windows. A click on a column sorts by it. The number behind a name says how many processes the program consists of. The symbol on the right moves the memory of a program to the page file: the program keeps running, but fetches back what it needs. This helps if you need a lot of RAM at once for a short time. Programs that Windows protects have no symbol. The gray rows are memory that belongs to no single program. With the tick **Free RAM automatically** this happens by itself on Windows: if the RAM is more than 90 % full while creating, all programs from 200 MB on go to the page file, at most every 5 minutes. mAIndory and the program you are working in stay in the RAM. **Free memory** empties VRAM and RAM. With the tick **Free memory before every new job** in the settings this happens by itself, with several pictures only once at the beginning. The first picture then takes a little longer, because the model is loaded again.

The finished pictures are in the installation folder under `Bilder` or in the folder set in `mAIndory.ini`. Every PNG file contains the prompt, model and LoRAs. Keep this in mind when you pass pictures on.

### Your own LoRA from one picture

With a LoRA, an invented figure looks the same in every new picture. You start with a portrait and a picture with the whole body, for Krea 2 also one of the upper body. All of them must have been made from text in mAIndory. Cut out is good, but not necessary. Remove tattoos first with **Change whole picture**, otherwise they easily wander to other places. It does not work with photos.

1. Open the picture in **My pictures** and click **Make training pictures for LoRA**. mAIndory checks how large the face is.
2. If it is small, for example in a full-body picture: choose **Make a portrait first** and create the 4 variants. Open the best portrait in **My pictures** and click **Make training pictures for LoRA** there again. This way eyes and face are sharp, and the pose changes from picture to picture.
3. Choose the way under **Which kind?**:
   - **FLUX 3 Klein Best Practice**, first with **4 pictures as a test**, then with **all 26 pictures** (for photorealistic figures): mAIndory sets the model, the LoRA for natural skin and the values itself. If the model or the LoRA is missing, the window says where to get it. You choose the **Picture with the whole body**, the **build** and whether the figure is a man or a woman. Ideally the figure wears swimwear in the picture, is barefoot and visible from head to toe, because the model has to guess covered parts of the body. Pictures of the face are made from the portrait only. All others are made from both pictures at once: face, hair and skin from the portrait, the build from the picture with the whole body. For pictures of the upper body mAIndory enlarges the upper body from it. With a model other than FLUX 3 they are still made only from the picture with the whole body.
   - **Krea 2 Best Practice**, also first with **4 pictures as a test**, then with **all 26 pictures**: the same pictures, but with Krea 2 Turbo and without further downloads. This needs 3 pictures of the figure: the opened portrait, the **Picture with the whole body** and a **Picture of the upper body**. Every new picture is made from exactly one of them, because with two pictures of the same person Krea 2 easily shows the figure twice. In the picture of the upper body the figure should be visible from the hips up, with a large, sharp face. All three must have been made from text in mAIndory. The new pictures have 2 megapixels and take longer.

   In the **Picture with the whole body** the figure should have room above the head and be in soft light. The LoRA does not learn what is not visible in any picture. Then click **Fill in training pictures**. You can still change lines afterwards. **Every scene with its own seed** is ticked so that the poses differ more. Finally click the button that creates the 4 or 26 pictures.
4. If a picture went wrong, click it at the bottom and choose **Replace with a new one**. The old one goes to the trash of **My pictures** and can be brought back from there. Then click **Check and save as training pictures** below the pictures. Use ✕ to leave out all pictures in which the figure looks different, or replace them there. mAIndory checks every picture and frames it in red if the head is missing or touches the edge. Do not use these pictures, otherwise the finished LoRA easily cuts off heads. **Little room above the head** is only a hint. Also compare the descriptions briefly with the pictures: if they say something else than what is visible, the LoRA learns it wrong. You can also do this days later: in **My pictures**, choose the run in the filter **Training pictures** and click **Load this training run**. Then everything at the top is as it was right after creating: template, scenes, model and all pictures. For a face, [fal.ai recommends](https://fal.ai/learn/tools/how-to-use-krea-2-open-source) 6 to 20 pictures. If the body should be right too, include the upper body and the whole figure. More important than the number is that the figure looks the same in all pictures. If you want more to choose from, set 2 variants before creating and keep the better one of every scene.
5. Enter the name and the trigger name, for example “kinolook7 man”, and save. The folder and the ZIP file are under `Training` in the pictures folder.
6. Have the ZIP file trained by a training service, for example [fal.ai](#training-a-lora-at-falai-krea-2). **The pictures leave your own computer for this.**

### Training a LoRA at fal.ai (Krea 2)

This costs money: 1000 steps cost about $3 (as of December 2026). The LoRA then works with Krea 2, not with other models.

1. Open the [Krea 2 trainer by fal.ai](https://fal.ai/models/fal-ai/krea-2-trainer), sign in and add credit.
2. Fill in the fields. Some may be under **Additional Settings**:

   | Field | What to enter |
   |---|---|
   | Images Data URL | upload the ZIP file from the folder `Training` in the pictures folder |
   | Trigger Phrase | the same trigger name as when saving the training pictures, for example `kinolook7 man` |
   | Auto Captioning | **Off**, the descriptions are already in the ZIP file |
   | Steps | **1000**. With 1500, a LoRA became almost twice as strong in a test and hardly followed the prompt any more. The preset 100 is only a trial run |
   | Learning Rate | leave it as it is |
   | Resolution | **1024**, for a finer face |

3. Start the training and wait until **Completed** appears. Then click **Show files** and download the file ending in `.safetensors`. You do not need the `.json`.
4. **Convert:** In the installation folder of mAIndory, drag the downloaded file onto **LoRA umwandeln.cmd** (“convert LoRA”) and enter a name. This program is in German. The matching copy always goes to `ComfyUI\models\loras`, even if a second folder for models is set. The original stays unchanged. Without this step the LoRA is in the list but has no effect, because fal.ai names the parts in the file differently from ComfyUI. The program then shows how strong the text parts of the LoRA are and offers a second copy without them. Decline for now with Enter.
5. Click **Reset** in mAIndory. With the pencil next to the LoRA, enter a short name and the trigger name from the training. In the prompt, the name is then enough.
6. To try it out, choose **Krea 2**, tick the LoRA with strength 1 and create a picture without a template. If the pictures do not follow the prompt and always look like the training pictures, the LoRA was trained for too long. **Compare LoRA strengths** with, for example, `0.2 0.3 0.4 0.6 0.8` shows up to which strength the prompt is still followed.
7. If that does not help either: drag the LoRA from the folder `loras` onto **LoRA umwandeln.cmd** once more and answer the question about the copy without text parts with `j` (yes). The copy is named like the LoRA with `-ohne-Text` (“without text”) added, the original stays. Text parts process the prompt. If they are trained too strongly, they drown it out. With one LoRA in a test, the prompt was followed again afterwards, but this is no guarantee. If the likeness suffers, use the original with a lower strength.

Other Krea 2 LoRAs go into the folder `loras` without converting. You can also show their text parts and leave them out in a copy this way, if the file uses the names of ComfyUI. If the log says “lora key not loaded”, the file does not fit the model.

### Editing countries, features and scenes yourself (optional)

What you can choose in **Characters** and **Scene catalog** can be changed in the **list editor**. The original always stays unchanged.

1. In the window **Characters** or **Scene catalog** click **Own list**, then **Open editor**.
2. Choose the **area** on the left, for example **Clothes**, and click **New entry**. Or click an existing entry and change it. **Copy as template** takes over its details for a new one.
3. Fill in the fields and **Save**. Write the descriptions in English.
4. Back in mAIndory, click **Apply changes**.

**Swimwear:** Area **Clothes → New entry → Swimwear or underwear, barefoot**. The fields are already filled in with an example, just adjust color and cut. Below you see what goes into the prompt.

Completely new features, that is additional selection fields, are not possible this way. Use the **special features to tick** for that. Names from the original are fixed, because saved characters look for them.

mAIndory remembers your own list, also after a restart and after an update. It replaces the original completely: new entries of a later version are only in the original. **Back to the original** discards your own list.

**With files:** **Save my list** saves the list as a file, for example as a backup or to pass it on. **Load own list** reads it in again. If something is missing in a file, **Open file** in the editor helps: it says which entry is incomplete, and you can complete it there.

### Encrypting pictures (optional)

Off until you turn it on. Only mAIndory can open encrypted pictures, with the same Windows account on the same PC. No additional programs are needed, Windows does the encryption (AES-256).

1. **Gear → Turn on**. mAIndory shows the **recovery key**.
2. Keep the key outside the PC, for example in a password safe, and enter its last 4 characters to confirm. From now on new pictures are encrypted.
3. **Encrypt existing pictures** adds the old ones. **Decrypt all pictures** undoes everything. Both can be cancelled and continued later.

**Backup and new PC:** The pictures in the backup stay encrypted. On another PC or after a new Windows installation mAIndory asks for the recovery key. **Without it the pictures are lost.** Older backups still contain the pictures unprotected, so make a new one after encrypting.

This stays readable for anyone:

- Pictures that leave mAIndory: downloads, **Copy to …**, **Export all …**, **Save as JPG**, shared copies and training pictures
- Presets with their prompt and their categories, scene lists, your own scenes, saved characters, changed descriptions of training pictures, favorites, folder names and file names
- possibly remains of earlier files, for example in the thumbnails of Windows, in the cache of the browser or on the SSD

Anyone sitting at the unlocked PC can open mAIndory and see everything. The password helps against that.

**Password at start:** You can set it separately in the settings. mAIndory asks for it after every start and then stays open until the program is ended. If you forget the password, the recovery key opens mAIndory and removes it. Without encryption the password only protects the page; anyone can still open the picture files in the folder.

The key and the password are stored protected in `mAIndory-tresor.json` in the installation folder. Do not delete this file. On another PC it is worthless.

### Sharing pictures with a link (optional)

If you have your own [SkySend](https://github.com/Skyfay/SkySend) server, you can share pictures from **My pictures** encrypted with a link. Without an address in the settings the function is off and not visible.

1. Install the SkySend program, in PowerShell: `irm https://skysend.app/install.ps1 | iex`
2. Enter the address in the settings, for example `https://share.example.com`, save and restart mAIndory.
3. Open a picture in **My pictures** or tick several and click **Create link**.

- If the server requires a login, the browser opens for it. SkySend remembers it until it expires.
- mAIndory suggests a password. It is best to send the link and the password by separate ways.
- Prompt, model and LoRAs are removed from the copies first, unless you tick the option to keep them.
- While uploading, other programs of the same Windows user can read the password, because SkySend receives it as a start parameter.

### Helper for starting and ending (optional)

The helper is a small program next to mAIndory, for Windows only. It lets you start and end mAIndory, even if it hangs or has crashed. Its menu next to the clock is in German, its page in the browser in English or German.

1. Double-click the shortcut **mAIndory Helfer** in the installation folder. The icon of mAIndory appears next to the clock, perhaps only after a click on the small arrow there.
2. Right-click the icon. A tick at **Helfer mit Windows starten** (“start helper with Windows”) starts it at every sign-in from then on.

- **mAIndory öffnen** (“open”) does the same as the desktop icon, and so does a double click on the icon. **Ohne Fenster starten** (“start without a window”) only starts the program. **Protokoll anzeigen** (“show log”) shows or hides the messages of the program.
- **mAIndory beenden** (“quit”) ends the program immediately. A picture that is being made is lost.
- The browser shows the same buttons at `http://127.0.0.1:8189`. This page, too, can only be reached on your own computer.
- It also shows how the computer is doing: load, memory, free space, power and battery, when it goes to sleep and when it was last restarted. With “fast startup” of Windows, shutting down does not count as a restart.
- **Stop sleeping while plugged in** keeps the computer reachable while it is plugged in. Pressing it again restores the previous time. Closing the lid and the sleep mode in the start menu still work.
- If the helper crashes, it restarts by itself after 10 seconds. When and why it ended is written in `helfer\helfer.log` in the installation folder.
- You can install the page as an app from the menu of the browser.
- The helper has no password of its own. If you make the page reachable from outside through a server of your own, you must put a login in front of it there.

### Photos of real people

For uploaded photos, LoRAs, Rebalance and modified models are locked, because the person might be real. **Change area**, **Extend picture**, **Make a video of it** and **As training pictures** only work with pictures that were provably made entirely from text. If such pictures are edited in mAIndory, they stay unlocked (from version 0.6.12.0). Only edit photos of other people with their consent.

## Updating and removing

- **Check for a new version:** The button in the help (question mark at the top right) asks GitHub for new versions of mAIndory and ComfyUI. This also happens by itself when the page is opened. Nothing about you or your pictures is sent. If there is a new mAIndory, **New version** appears at the top.
- **Update:** On Windows click **New version**, then **Install now**. mAIndory downloads the new version, installs it and restarts. ComfyUI and the models stay as they are. It also works by hand: download the new version, close mAIndory, start `Install.cmd` and enter the same folder. Pictures, models, lists, favorites, `mAIndory.ini`, the key and your own lists are kept.
- **Existing ComfyUI:** If you enter the folder of a portable ComfyUI installation (with `ComfyUI` and `python_embeded` in it), the installer goes on using it. ComfyUI 0.50.0 is tested.
- **Remove:** First decrypt encrypted pictures in the settings. Untick **Helfer mit Windows starten** and end the helper, if you use it. Save your own pictures from `Bilder`, then delete the installation folder and the desktop icon, and your own folder for models or pictures, if you set one. The installer creates nothing else.

## Troubleshooting

| Problem | Solution |
|---|---|
| “ComfyUI could not be unpacked” | `winget install 7zip.7zip`, then start `Install.cmd` again |
| Error message about CUDA, HIP or the driver | update the driver of the graphics card |
| “is not the one for AMD cards” | enter a new or empty folder, then the installer downloads the right ComfyUI |
| “Out of memory” or very slow | choose the picture size “Normal” or “Small”, close other programs, click **Free memory** under **Load and memory** below the picture |
| mAIndory crashes and restarts | The reason is in `absturz.txt` in the installation folder: error message, step, memory and graphics card. mAIndory does not write prompts into it |
| “The models folder from mAIndory.ini is missing” | connect the drive or correct the path in `mAIndory.ini` |
| “The key for your encrypted pictures is missing” | click **Enter key** and type in the recovery key |
| The page looks old after an update | press Ctrl+Shift+R |

mAIndory can only be reached on your own computer (`127.0.0.1`, port 8188), not in the network.

## Components and licenses

The repository only contains the page and the scripts. The [MIT license](LICENSE) applies to them. The installer downloads everything else directly from the providers, and their licenses apply:

| Component | License |
|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 |
| [Krea 2 Turbo](https://huggingface.co/Comfy-Org/Krea-2) | Krea 2 Community License |
| [Krea 2 Identity Edit and General Edit](https://huggingface.co/conradlocke/krea2-identity-edit) | own license, free for private use only |
| [comfyui-krea2edit](https://github.com/lbouaraba/comfyui-krea2edit) | Apache-2.0 |
| [Krea2 Two Character Composer](https://github.com/cyberdeliaAI/comfyui-krea2-two-character-composer) (two figures), contains parts of [ComfyUI-Krea2-Regional](https://github.com/januspluto/ComfyUI-Krea2-Regional) | MIT |
| [krea2-anypaint](https://github.com/alexw5702-afk/krea2-anypaint) (extend picture, change an area thoroughly) | MIT |
| [Krea 2 AnyPaint](https://huggingface.co/yijunwang2/krea2-anypaint) (file for it) | Krea 2 Community License |
| [RBG Smart Seed Variance](https://github.com/RamonGuthrie/ComfyUI-RBG-SmartSeedVariance) (more variety) | GPL-3.0 |
| [Krea 2 Efficient Edit](https://github.com/BenDLH/comfyui-krea2-efficient-edit) (recompute only the changed part) | Apache-2.0 |
| [Z-Image-Turbo](https://huggingface.co/Comfy-Org/z_image_turbo) | Apache-2.0 |
| [Chroma1-HD](https://huggingface.co/Comfy-Org/Chroma1-HD) | Apache-2.0 |
| [T5-XXL](https://huggingface.co/comfyanonymous/flux_text_encoders) (text model for Chroma) | Apache-2.0 |
| [SDXL 1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) | OpenRAIL++ |
| [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) (chat and describing pictures) | Apache-2.0 |
| [Wan 2.2 TI2V 5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) (videos from pictures or text) | Apache-2.0 |
| [Real-ESRGAN](https://huggingface.co/Comfy-Org/Real-ESRGAN_repackaged) | BSD-3-Clause |
| [taehv](https://github.com/madebyollin/taehv) (live preview) | MIT |
| [SeedVR2](https://huggingface.co/Comfy-Org/SeedVR2) (sharpen photos) | Apache-2.0 |
| [SAM 3.1](https://huggingface.co/Comfy-Org/sam3.1) (find things) | SAM License |
| [SDPose](https://huggingface.co/Comfy-Org/SDPose) (read poses) | MIT |
| [Krea-2-pose-controlnet](https://huggingface.co/thedeoxen/Krea-2-pose-controlnet) (apply poses) | Apache-2.0 |
| [BiRefNet](https://huggingface.co/Comfy-Org/BiRefNet) (cut out person) | MIT |
| [AI Image Detector](https://huggingface.co/haywoodsloan/ai-image-detector-deploy) (detect AI pictures) | Apache-2.0 |
| [TruFor](https://github.com/grip-unina/TruFor) (show changed spots, not included) | nonprofit use only |
