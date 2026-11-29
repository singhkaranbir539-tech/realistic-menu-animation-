import json, base64, urllib.request, sys
V="nPczCjzI2devNBz1zQrb"
S=[
"Can we actually see the fifth dimension? And if it exists, why can't we see it right now? To understand that, let's see how dimensions actually work.",
"A point has zero dimensions. Extend it, and you get a line. Add another direction, a square. Add depth, and you get three-dimensional space.",
"Einstein combined three dimensions of space with time into four-dimensional spacetime. Massive objects curve this spacetime, producing what we experience as gravity.",
"In the 1920s, Kaluza and Klein explored a fifth dimension to connect gravity and electromagnetism. Klein proposed this extra spatial direction could be curled up.",
"From far away, a cable looks like a line. But an ant can walk around its surface. An additional direction becomes visible when we zoom in.",
"Scientists search for extra dimensions through particle collisions and gravity experiments. None has been confirmed. Reality could be bigger than the universe we can perceive.",
]
def tts_text(s):
    return s.replace("Kaluza","Kaloozah").replace("Klein","Kline").replace("1920s","nineteen-twenties")
for i,s in enumerate(S):
    body={"text":tts_text(s),"model_id":"eleven_multilingual_v2",
      "voice_settings":{"stability":0.55,"similarity_boost":0.8,"style":0.25,"use_speaker_boost":True,"speed":1.06},
      "previous_text":tts_text(S[i-1]) if i else None,"next_text":tts_text(S[i+1]) if i<5 else None}
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}/with-timestamps",
      data=json.dumps(body).encode(),headers={"xi-api-key":"dummy","Content-Type":"application/json","User-Agent":"curl/8"})
    d=json.load(urllib.request.urlopen(req))
    open(f"vo{i+1}.mp3","wb").write(base64.b64decode(d["audio_base64"]))
    json.dump({"display":s,"tts":tts_text(s),"align":d["alignment"]},open(f"vo{i+1}.json","w"))
    print(i+1, d["alignment"]["character_end_times_seconds"][-1])
