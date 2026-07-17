import json
import tempfile

import boto3
import httpx

RAW_AUDIO_BUCKET = "softwareofchoice-raw-audio"


class S3Client:
    def __init__(self):
        self._s3 = boto3.resource("s3")

    def upload_from_url(self, url: str, key: str, bucket: str = RAW_AUDIO_BUCKET) -> None:
        with httpx.stream("GET", url, follow_redirects=True) as response:
            response.raise_for_status()
            with tempfile.NamedTemporaryFile() as tmp:
                for chunk in response.iter_bytes():
                    tmp.write(chunk)
                tmp.flush()
                tmp.seek(0)
                self._s3.Bucket(bucket).upload_fileobj(tmp, key)

    def upload_bytes(self, data: bytes, key: str, bucket: str = RAW_AUDIO_BUCKET) -> None:
        self._s3.Bucket(bucket).put_object(Key=key, Body=data)

    def upload_jamendo_track_audio(self, track: dict) -> str:
        key = f"jamendo/{track['id']}/audio.mp3"
        self.upload_from_url(track["audiodownload"], key)
        return key

    def upload_jamendo_track_metadata(self, track: dict) -> str:
        key = f"jamendo/{track['id']}/metadata.json"
        self.upload_bytes(json.dumps(track).encode("utf-8"), key)
        return key

    def upload_jamendo_track(self, track: dict) -> None:
        self.upload_jamendo_track_audio(track)
        self.upload_jamendo_track_metadata(track)
