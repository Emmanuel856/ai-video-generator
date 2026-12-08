import streamlit as st
import requests
import base64
import os

st.set_page_config(
    page_title="AI Video Generator",
    page_icon="🎬",
    layout="wide"
)

API_URL = "https://ai.api.nvidia.com/v1/cosmos/nvidia/cosmos3-nano"

st.title("🎬 AI Video Generator")
st.write("Create AI videos from text, images, and existing videos.")

st.sidebar.header("Video Settings")

mode = st.sidebar.selectbox(
    "Generation Mode",
    [
        "Text to Video",
        "Image to Video",
        "Video to Video"
    ]
)

duration = st.sidebar.selectbox(
    "Video Duration (seconds)",
    [4, 6, 8, 10, 12]
)

orientation = st.sidebar.selectbox(
    "Video Orientation",
    ["Landscape", "Portrait"]
)

resolution = (
    "480_16_9"
    if orientation == "Landscape"
    else "480_9_16"
)

quality = st.sidebar.slider(
    "Generation Steps",
    1, 100, 35
)

guidance = st.sidebar.slider(
    "Prompt Guidance",
    1.0, 7.0, 4.0
)

fps = st.sidebar.selectbox(
    "Frames Per Second",
    [24, 30]
)

st.subheader("Create Your Video")

prompt = st.text_area(
    "Describe the video you want:",
    placeholder="Describe your video scene in detail...",
    height=150
)

uploaded_file = None

if mode == "Image to Video":
    uploaded_file = st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg", "webp"]
    )

    if uploaded_file:
        st.image(uploaded_file, width=350)

elif mode == "Video to Video":
    uploaded_file = st.file_uploader(
        "Upload a video",
        type=["mp4", "mov", "webm"]
    )

    if uploaded_file:
        st.video(uploaded_file)

if st.button("🎥 Generate Video", type="primary"):

    if not prompt.strip():
        st.error("Please enter a video description.")

    elif mode != "Text to Video" and not uploaded_file:
        st.error("Please upload your input file.")

    else:

        api_key = st.secrets.get(
            "NVIDIA_API_KEY",
            os.getenv("NVIDIA_API_KEY", "")
        )

        if not api_key:
            st.error(
                "NVIDIA API key is missing. "
                "Please configure it in Streamlit Secrets."
            )

        else:

            model_mode = {
                "Text to Video": "text2video",
                "Image to Video": "image2video",
                "Video to Video": "video2video"
            }[mode]

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            payload = {
                "model_mode": model_mode,
                "prompt": prompt,
                "resolution": resolution,
                "num_frames": duration * fps,
                "num_inference_steps": quality,
                "guidance_scale": guidance,
                "fps": fps
            }

            if uploaded_file:

                file_data = base64.b64encode(
                    uploaded_file.getvalue()
                ).decode("utf-8")

                mime_type = uploaded_file.type

                payload["input_reference"] = (
                    f"data:{mime_type};base64,{file_data}"
                )

            try:

                with st.spinner(
                    "Generating your video. Please wait..."
                ):

                    response = requests.post(
                        API_URL,
                        headers=headers,
                        json=payload,
                        timeout=1800
                    )

                    if response.status_code != 200:
                        st.error(
                            f"API Error {response.status_code}: "
                            f"{response.text}"
                        )
                        st.stop()

                    result = response.json()

                    if not result.get("b64_video"):
                        st.error(
                            "The API did not return a video."
                        )
                        st.stop()

                    video_bytes = base64.b64decode(
                        result["b64_video"]
                    )

                st.success("Your video has been generated!")

                st.video(video_bytes)

                st.download_button(
                    "⬇️ Download MP4",
                    data=video_bytes,
                    file_name="ai_generated_video.mp4",
                    mime="video/mp4"
                )

            except requests.exceptions.Timeout:
                st.error(
                    "The request timed out. "
                    "The generation may still have completed."
                )

            except Exception as error:
                st.error(
                    f"Video generation failed: {error}"
                )

st.divider()

st.caption(
    "AI Video Generator | Powered by NVIDIA Cosmos3 Nano"
)
