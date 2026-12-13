import math
import shutil
import subprocess
from pathlib import Path

import streamlit as st

import editor
import pipeline
from download import download
from dub import dub

st.set_page_config(
    page_title="Video Tool",
    page_icon=":material/movie:",
    layout="centered",
    initial_sidebar_state="expanded",
)

VOICES = {
    "ស្រី (Sreymom)": "km-KH-SreymomNeural",
    "ប្រុស (Piseth)": "km-KH-PisethNeural",
}
VIDEO_EXT = {".mp4", ".mov", ".mkv"}
EFFECT_LABELS = {
    "zoom_in": "Zoom ចូល",
    "zoom_out": "Zoom ចេញ",
    "pan_left": "ផ្លាស់ឆ្វេង",
    "pan_right": "ផ្លាស់ស្តាំ",
    "none": "គ្មាន",
}
TRANSITION_LABELS = {
    "none": "គ្មាន",
    "fade": "Fade",
    "dissolve": "Dissolve",
    "wipeleft": "Wipe ឆ្វេង",
    "slideleft": "Slide ឆ្វេង",
    "circleopen": "រង្វង់បើក",
    "radial": "Radial",
    "pixelize": "Pixel",
    "zoomin": "Zoom ចូល",
}


def upload_signature(files):
    return tuple(
        (getattr(f, "file_id", None), f.name, f.size) for f in files
    )


def persist_uploads(files, folder):
    """Write uploads once per selection so later widget changes do not recopy them."""
    files = list(files or [])
    dest = Path(folder)
    sig = upload_signature(files)
    state_key = f"upload:{folder}"
    cached = st.session_state.get(state_key)
    if cached and cached["sig"] == sig:
        paths = [Path(p) for p in cached["paths"]]
        if all(p.exists() for p in paths):
            return paths
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, f in enumerate(files):
        path = dest / f"{i:03}_{Path(f.name).name}"
        path.write_bytes(f.getbuffer())
        paths.append(path)
    st.session_state[state_key] = {"sig": sig, "paths": [str(p) for p in paths]}
    return paths


def display_name(path):
    name = path.name
    return name.split("_", 1)[1] if "_" in name else name


@st.cache_data(show_spinner=False)
def probe_duration(path, size):
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                path,
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        duration = float(out)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None
    return duration if duration > 0 else None


def remember_result(slot, path):
    st.session_state[f"result:{slot}"] = str(path)


def show_result(slot, download_name):
    path = st.session_state.get(f"result:{slot}")
    if not path or not Path(path).exists():
        return
    with st.container(border=True):
        st.success("រួចរាល់", icon=":material/check_circle:")
        st.video(path, alt="វីដេអូដែលបានបង្កើត")
        st.download_button(
            "ទាញយកវីដេអូ",
            Path(path).read_bytes(),
            download_name,
            "video/mp4",
            icon=":material/download:",
            width="stretch",
            key=f"dl-{slot}",
        )


def run_job(label, work, slot):
    try:
        with st.status(label, expanded=True) as status:
            try:
                out = work(status)
                status.update(label="រួចរាល់", state="complete")
            except Exception:
                status.update(label="មានបញ្ហា", state="error")
                raise
        remember_result(slot, out)
    except Exception as exc:
        st.session_state.pop(f"result:{slot}", None)
        st.error(str(exc), icon=":material/error:")


st.title("Video tool")
st.caption("រូបភាពទៅវីដេអូ · បញ្ចូលសំឡេងខ្មែរ · កាត់ត និងបន្ថែម effect")

with st.sidebar:
    st.header("សំឡេង")
    voice_name = st.segmented_control(
        "សំឡេងអាន",
        list(VOICES),
        default="ស្រី (Sreymom)",
        required=True,
        width="stretch",
    )
    st.caption("ប្រើសម្រាប់វីដេអូពីរូបភាព និង dub។")
    st.header("របៀបប្រើ")
    st.markdown(
        "1. **រូបភាព** — ដាក់រូប និងអត្ថបទអង់គ្លេសមួយបន្ទាត់ក្នុងមួយប្រយោគ\n"
        "2. **Dub** — បិទភ្ជាប់ link វីដេអូខ្លីដែលអ្នកមានសិទ្ធិប្រើ\n"
        "3. **Editor** — តម្រៀបឈុត កំណត់ចន្លោះពេល បន្ថែម effect និងភ្លេង"
    )

voice_id = VOICES[voice_name or "ស្រី (Sreymom)"]
tab_images, tab_dub, tab_edit = st.tabs([
    ":material/image: រូបភាព",
    ":material/link: Dub",
    ":material/content_cut: Editor",
])

with tab_images:
    files = st.file_uploader(
        "រូបភាព",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="t1_files",
        help="អាចជ្រើសច្រើនសន្លឹក។ លំដាប់ឯកសារគឺជាលំដាប់ក្នុងវីដេអូ។",
    )
    images = persist_uploads(files, "images_upload")
    if images:
        with st.grid("auto", min_column_width=140, gap="small"):
            for image in images:
                st.image(
                    str(image),
                    caption=display_name(image),
                    alt=f"រូបភាព {display_name(image)}",
                )
    else:
        st.caption("មិនទាន់មានរូបភាព។")

    script = st.text_area(
        "អត្ថបទអង់គ្លេស",
        "Hello, welcome!\nThis is my first video.\nThank you for watching.",
        height=160,
        help="មួយបន្ទាត់ក្នុងមួយប្រយោគ។ អត្ថបទត្រូវបានបកប្រែទៅភាសាខ្មែរ មុនពេលអាន។",
    )
    if st.button(
        "បង្កើតវីដេអូ",
        type="primary",
        icon=":material/movie:",
        width="stretch",
        key="b1",
    ):
        lines = [line.strip() for line in script.splitlines() if line.strip()]

        def work(status):
            if not images:
                raise ValueError("សូមដាក់រូបភាពយ៉ាងតិចមួយសន្លឹក។")
            if not lines:
                raise ValueError("សូមវាយអត្ថបទយ៉ាងតិចមួយបន្ទាត់។")
            status.write("កំពុងបកប្រែ អាន និងផ្គុំវីដេអូ…")
            pipeline.VOICE = voice_id
            return pipeline.build(lines, "images_upload", "km-KH", "final.mp4")

        run_job("កំពុងបង្កើតវីដេអូ", work, "images")
    show_result("images", "final.mp4")

# with tab_dub:
#     st.caption("ប្រើតែវីដេអូដែលអ្នកមានសិទ្ធិ។ សាកជាមួយវីដេអូ ១–២ នាទីជាមុន។")
#     url = st.text_input(
#         "Link វីដេអូ",
#         placeholder="https://",
#         key="dub_url",
#     )
#     if st.button(
#         "Dub ជាភាសាខ្មែរ",
#         type="primary",
#         icon=":material/record_voice_over:",
#         width="stretch",
#         key="b2",
#     ):
#         def work(status):
#             if not url.strip():
#                 raise ValueError("សូមបិទភ្ជាប់ link។")
#             status.write("កំពុងទាញវីដេអូ…")
#             download(url.strip(), "input.mp4")
#             status.write("កំពុង dub ជាភាសាខ្មែរ… ជំហាននេះអាចចំណាយពេលច្រើន។")
#             out = dub("input.mp4", "dubbed.mp4", voice_id)
#             Path("input.mp4").unlink(missing_ok=True)
#             return out

#         run_job("កំពុង dub", work, "dub")
#     show_result("dub", "dubbed_khmer.mp4")
with tab_dub:
    st.caption("ប្រើតែវីដេអូដែលអ្នកមានសិទ្ធិ។ សាកជាមួយវីដេអូ ១–២ នាទីជាមុន។")
    video_file = st.file_uploader(
        "វីដេអូ",
        type=["mp4", "mov", "mkv"],
        key="dub_file",
    )
    url = st.text_input(
        "ឬ Link វីដេអូ (អាចមិនដំណើរការលើ YouTube)",
        placeholder="https://",
        key="dub_url",
    )
    if st.button(
        "Dub ជាភាសាខ្មែរ",
        type="primary",
        icon=":material/record_voice_over:",
        width="stretch",
        key="b2",
    ):
        def work(status):
            if video_file:
                Path("input.mp4").write_bytes(video_file.getbuffer())
            elif url.strip():
                status.write("កំពុងទាញវីដេអូ…")
                download(url.strip(), "input.mp4")
            else:
                raise ValueError("សូម Upload វីដេអូ ឬបិទភ្ជាប់ link។")
            status.write("កំពុង dub ជាភាសាខ្មែរ… ជំហាននេះអាចចំណាយពេលច្រើន។")
            out = dub("input.mp4", "dubbed.mp4", voice_id)
            Path("input.mp4").unlink(missing_ok=True)
            return out

        run_job("កំពុង dub", work, "dub")
    show_result("dub", "dubbed_khmer.mp4")

with tab_edit:
    uploads = st.file_uploader(
        "រូបភាព និងវីដេអូ",
        type=["jpg", "jpeg", "png", "webp", "mp4", "mov", "mkv"],
        accept_multiple_files=True,
        key="ed_files",
        help="លំដាប់ដែលជ្រើសគឺជាលំដាប់ឈុត។",
    )
    clips = persist_uploads(uploads, "edit_upload")
    items = []
    clip_errors = []
    if not clips:
        st.caption("មិនទាន់មានឈុត។")
    for index, path in enumerate(clips):
        is_video = path.suffix.lower() in VIDEO_EXT
        token = f"{index}-{path.name}-{path.stat().st_size}"
        with st.container(border=True):
            preview, controls = st.columns([1, 2], vertical_alignment="center")
            with preview:
                if is_video:
                    duration = probe_duration(str(path), path.stat().st_size)
                    label = f"{duration:.1f} វិ" if duration else "—"
                    st.metric("រយៈពេល", label)
                else:
                    st.image(
                        str(path),
                        alt=f"ឈុត {display_name(path)}",
                    )
            with controls:
                kind = "វីដេអូ" if is_video else "រូបភាព"
                st.markdown(f":violet-badge[{index + 1}] **{display_name(path)}**")
                st.caption(kind)
                if is_video:
                    duration = probe_duration(str(path), path.stat().st_size)
                    span = math.floor(duration * 10) / 10 if duration else 0
                    if span >= 0.5:
                        start = st.slider(
                            "ចាប់ផ្តើម (វិនាទី)",
                            0.0,
                            span,
                            0.0,
                            0.1,
                            key=f"s-{token}",
                        )
                        end = st.slider(
                            "ចប់ (វិនាទី)",
                            0.0,
                            span,
                            min(5.0, span),
                            0.1,
                            key=f"e-{token}",
                        )
                        if end < start:
                            start, end = end, start
                        if end - start < 0.5:
                            clip_errors.append(display_name(path))
                            st.caption("ជ្រើសយ៉ាងតិច ០.៥ វិនាទី។")
                        items.append({
                            "type": "video",
                            "path": str(path),
                            "start": start,
                            "end": end,
                        })
                    else:
                        start = st.number_input(
                            "ចាប់ផ្តើម (វិនាទី)",
                            min_value=0.0,
                            value=0.0,
                            step=0.1,
                            key=f"s-{token}",
                        )
                        end = st.number_input(
                            "ចប់ (វិនាទី)",
                            min_value=0.5,
                            value=5.0,
                            step=0.1,
                            key=f"e-{token}",
                        )
                        items.append({
                            "type": "video",
                            "path": str(path),
                            "start": start,
                            "end": max(end, start + 0.5),
                        })
                else:
                    duration = st.slider(
                        "រយៈពេល (វិនាទី)",
                        1.0,
                        10.0,
                        3.0,
                        0.5,
                        key=f"d-{token}",
                    )
                    effect = st.selectbox(
                        "Effect",
                        editor.EFFECTS,
                        format_func=lambda name: EFFECT_LABELS.get(name, name),
                        key=f"f-{token}",
                    )
                    items.append({
                        "type": "image",
                        "path": str(path),
                        "duration": duration,
                        "effect": effect,
                    })

    with st.container(border=True):
        st.subheader("រចនាទាំងមូល")
        look = st.segmented_control(
            "ពណ៌",
            list(editor.LOOKS),
            default="ដើម",
            required=True,
            width="stretch",
        )
        setting_col, fade_col = st.columns([2, 1], vertical_alignment="bottom")
        transition = setting_col.selectbox(
            "Transition",
            editor.TRANSITIONS,
            index=editor.TRANSITIONS.index("fade"),
            format_func=lambda name: TRANSITION_LABELS.get(name, name),
        )
        fade = fade_col.toggle("Fade ចូល និងចេញ", value=True)
        music = st.file_uploader(
            "ភ្លេងផ្ទៃខាងក្រោយ",
            type=["mp3", "wav", "m4a"],
            key="ed_music",
            help="ជាជម្រើស។ ភ្លេងត្រូវបានកាត់ឱ្យស្មើរយៈពេលវីដេអូ។",
        )

    if st.button(
        "ផ្គុំវីដេអូ",
        type="primary",
        icon=":material/content_cut:",
        width="stretch",
        key="b3",
    ):
        def work(status):
            if not items:
                raise ValueError("សូមដាក់រូបភាព ឬវីដេអូយ៉ាងតិចមួយ។")
            if clip_errors:
                names = ", ".join(clip_errors)
                raise ValueError(f"ឈុតខ្លីពេក៖ {names}")
            music_path = None
            if music:
                music_path = "edit_music" + Path(music.name).suffix.lower()
                Path(music_path).write_bytes(music.getbuffer())
            status.write("កំពុងកាត់ត និងដាក់ transition…")
            return editor.render(
                items,
                transition,
                0.8,
                look or "ដើម",
                fade,
                music_path,
            )

        run_job("កំពុងផ្គុំវីដេអូ", work, "edit")
    show_result("edit", "edited.mp4")
