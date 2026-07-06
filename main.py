from jamendo_client import JamendoClient

def main():
    client = JamendoClient()
    tracks = client.get_tracks()
    print(tracks)


if __name__ == "__main__":
    main()
