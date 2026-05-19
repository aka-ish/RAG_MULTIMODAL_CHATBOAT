from moviepy import VideoFileClip
import os


def extract_audio_from_video(video_path):

    # Create audio filename
    audio_path = os.path.splitext(video_path)[0] + ".mp3"

    # Load video
    video = VideoFileClip(video_path)

    # Extract audio
    video.audio.write_audiofile(audio_path)

    # Close video
    video.close()

    return audio_path