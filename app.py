import streamlit as st
import requests
import base64
import os

st.set_page_config(
    page_title="AI Video Generator",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 AI Video Generator")
st.write("Create videos from text prompts or images using AI.")

st.sidebar.header("Video Settings")

mode = st.sidebar.selectbox(
    "Generation Mode",
    ["Text to Video", "Image to Video"]
)

duration = st.sidebar.selectbox(
    "Video Duration",
    [4, 6, 8, 10, 12]
)

orientation = st.sidebar.selectbox(
    "Video Orientation",
    ["Landscape", "Portrait"]
)

size = (
    "832x480" if orientation == "Landscape"
    else "480x832"
)

quality = st.sidebar.slider(
    "Generation Steps",
    10, 100, 50
)

cfg_scale = st.sidebar.slider(
    "Prompt Guidance",
    2.0, 10.0, 5.0
)

st.subheader("Create Your Video")

prompt = st.text_area(
    "Describe the video you want to create:",
    placeholder="Example: A beautiful cinematic scene of a young woman walking through a green forest..."
)

uploaded_image = None

if mode == "Image to Video":
    uploaded_image = st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_image:
        st.image(uploaded_image, width=300)

if st.button("🎥 Generate Video", type="primary"):

    if not prompt.strip():
        st.error("Please enter a video description.")

    elif mode == "Image to Video" and not uploaded_image:
        st.error("Please upload an image.")

    else:
        st.info("Video generation will start when the AI server is connected.")

        api_url = os.getenv("NVIDIA_NIM_BASE_URL", "").rstrip("/")
        api_key = os.getenv("NVIDIA_API_KEY", "")

        if not api_url or not api_key:
            st.warning(
                "AI server is not connected yet. "
                "We will configure the server in the next steps."
            )

        else:
            try:
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }

                payload = {
                    "model": "wan-ai/wan2.2",
                    "prompt": prompt,
                    "size": size,
                    "seconds": duration,
                    "steps": quality,
                    "cfg_scale": cfg_scale
                }

                if mode == "Image to Video":
                    image_data = base64.b64encode(
                        uploaded_image.getvalue()
                    ).decode("utf-8")

                    mime_type = uploaded_image.type

                    payload["input_reference"] = (
                        f"data:{mime_type};base64,{image_data}"
                    )

                response = requests.post(
                    f"{api_url}/v1/videos/generations",
                    headers=headers,
                    json=payload,
                    timeout=1800
                )

                response.raise_for_status()

                result = response.json()
                video_data = result["data"]["b64_json"]
                video_bytes = base64.b64decode(video_data)

                st.success("Your video has been generated!")
                st.video(video_bytes)

                st.download_button(
                    "⬇️ Download MP4",
                    data=video_bytes,
                    file_name="ai_generated_video.mp4",
                    mime="video/mp4"
                )

            except Exception as error:
                st.error(f"Video generation failed: {error}")

st.divider()

st.caption(
    "AI Video Generator | Text-to-Video and Image-to-Video"
)
