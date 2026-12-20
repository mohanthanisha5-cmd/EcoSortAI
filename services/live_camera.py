
import av
import threading
import time
from collections import Counter, deque

import streamlit as st
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
from streamlit_autorefresh import st_autorefresh

from services.predict import predict_waste


# Classification settings
REQUIRED_FRAMES = 5
MINIMUM_VOTES = 3
CONFIDENCE_THRESHOLD = 70.0


class WasteVideoProcessor(VideoProcessorBase):

    def __init__(self):
        self.lock = threading.Lock()
        self.new_frame = threading.Event()

        self.latest_image = None
        self.history = deque(maxlen=REQUIRED_FRAMES)
        self.last_error = None

        # Background prediction worker
        self.worker = threading.Thread(
            target=self.prediction_worker,
            daemon=True
        )
        self.worker.start()

    def recv(self, frame):

        image = frame.to_image().convert("RGB")

        with self.lock:
            self.latest_image = image

        self.new_frame.set()

        # Return camera frame immediately
        return frame

    def prediction_worker(self):

        while True:

            self.new_frame.wait()
            self.new_frame.clear()

            with self.lock:
                image = self.latest_image

            if image is None:
                continue

            try:
                image = image.resize((224, 224))

                result = predict_waste(image)

                with self.lock:
                    self.history.append(result)
                    self.last_error = None

            except Exception as error:

                with self.lock:
                    self.last_error = str(error)

            # Avoid overloading the CPU
            time.sleep(0.5)

    def get_result(self):

        with self.lock:

            if self.last_error:
                return {
                    "status": "error",
                    "error": self.last_error
                }

            results = list(self.history)

        if not results:
            return {
                "status": "waiting",
                "samples": 0
            }

        counts = Counter(
            item["category"] for item in results
        )

        category, votes = counts.most_common(1)[0]

        matching_results = [
            item for item in results
            if item["category"] == category
        ]

        average_confidence = sum(
            item["confidence"] for item in matching_results
        ) / len(matching_results)

        if len(results) < REQUIRED_FRAMES:
            return {
                "status": "collecting",
                "samples": len(results),
                "required": REQUIRED_FRAMES,
                "category": category,
                "votes": votes,
                "confidence": average_confidence
            }

        if (
            votes >= MINIMUM_VOTES
            and average_confidence >= CONFIDENCE_THRESHOLD
        ):
            status = "success"
        else:
            status = "uncertain"

        return {
            "status": status,
            "category": category,
            "votes": votes,
            "confidence": round(average_confidence, 2),
            "vote_counts": dict(counts)
        }

    def reset_history(self):

        with self.lock:
            self.history.clear()
            self.last_error = None


def show_live_camera():

    st.title("📷 Real-Time AI Waste Detection")

    st.write(
        "Show one waste item clearly in front of your camera. "
        "The AI will analyse five predictions before displaying "
        "a final classification."
    )

    st.info(
        "Tip: Use good lighting, a plain background, "
        "and keep the complete object visible."
    )

    ctx = webrtc_streamer(
        key="ecosort-live-camera",
        video_processor_factory=WasteVideoProcessor,
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True
    )

    if ctx.state.playing:

        st_autorefresh(
            interval=1500,
            key="ecosort-live-refresh"
        )

    if ctx.video_processor:

        processor = ctx.video_processor
        result = processor.get_result()

        if st.button("🔄 Reset Predictions"):
            processor.reset_history()
            st.rerun()

        if result["status"] == "waiting":

            st.info("Waiting for camera predictions...")

        elif result["status"] == "collecting":

            st.info(
                f"Analysing frames: {result['samples']}/"
                f"{result['required']}"
            )

            st.write(
                f"Current leading category: "
                f"{result['category'].upper()}"
            )

        elif result["status"] == "success":

            st.success(
                f"Detected Waste: {result['category'].upper()}"
            )

            st.metric(
                "Average Confidence",
                f"{result['confidence']:.2f}%"
            )

            st.metric(
                "Matching Predictions",
                f"{result['votes']}/5"
            )

            st.subheader("Prediction Votes")

            for category, votes in result["vote_counts"].items():

                st.write(
                    f"{category.upper()}: {votes}/5"
                )

        elif result["status"] == "uncertain":

            st.warning(
                "Uncertain classification. "
                "Please improve lighting or reposition the object."
            )

            st.write(
                f"Possible category: {result['category'].upper()}"
            )

            st.write(
                f"Matching predictions: {result['votes']}/5"
            )

            st.write(
                f"Average confidence: "
                f"{result['confidence']:.2f}%"
            )

            st.write(
                "Try another scan using the Reset Predictions button."
            )

        elif result["status"] == "error":

            st.error(result["error"])
