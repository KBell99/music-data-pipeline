import json

from jamendo_client import JamendoClient
from s3_client import S3Client

def main():
    client = JamendoClient()
    tracks = client.get_tracks(limit=10)
    with open("tracks.json", "w") as f:
        json.dump(tracks, f, indent=2)

    s3 = S3Client()
    for track in tracks:
        s3.upload_jamendo_track(track)
        print(f"uploaded {track['id']}")


if __name__ == "__main__":
    main()
