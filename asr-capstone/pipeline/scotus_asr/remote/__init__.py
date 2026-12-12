"""Running Nemotron 3.5 Transcribe on a rented RunPod card, driven from the laptop.

The pod only serves the model. Everything else happens here: cutting the audio,
sending it piece by piece, saving each answer as it arrives, watching the money, and
turning the pod off. If the money runs out or anything breaks, the only work lost is
the pieces in flight. See `asr-capstone/runpod-nemotron-estimate.md` and
`python -m scotus_asr.remote --help`.

One job per module:

    keys.py              the RunPod key: where it lives, and never printing it
    runpod_api.py        the only code that talks to RunPod
    budget.py            when to stop spending (pure decisions, no network)
    pod.py               renting one pod, waiting for it, always terminating it
    pod_setup.sh         what runs on the pod: watchdog, install, model server
    chunks.py            cutting recordings into pieces and encoding them
    nemotron_client.py   sending one piece to the model and reading the answer
    work.py              which pieces are done, and assembling finished recordings
    runner.py            the loop that ties them together
"""
