mkdir -p converted && find . -maxdepth 1 -type f -name '*.mp4' -size +9M -exec ffmpeg -n -i {} -c:v av1_nvenc -preset p5 -rc vbr -cq 26 -b:v 0 -c:a copy converted/{} \;

python test/test-pixverse-video.py --model v6 --prompt samples/prompt-madmax.txt --image samples/char-madmax.jpg --duration 6 --resolution 1080p
python test/test-pixverse-video.py --model v6 --prompt samples/prompt-toon.txt --image samples/char-toon.jpg --duration 6 --resolution 1080p
python test/test-pixverse-video.py --model v6 --prompt samples/prompt-sensual.txt --image samples/char-sensual.jpg --duration 6 --resolution 1080p
python test/test-pixverse-video.py --model v6 --prompt samples/prompt-gown.txt --image samples/char-gown.jpg --duration 6 --resolution 1080p

python test/test-pixverse-video.py --model v7 --prompt samples/prompt-madmax.txt --ref samples/char-madmax.jpg --duration 6 --resolution 1080p
python test/test-pixverse-video.py --model v7 --prompt samples/prompt-toon.txt --ref samples/char-toon.jpg --duration 6 --resolution 1080p
python test/test-pixverse-video.py --model v7 --prompt samples/prompt-sensual.txt --ref samples/char-sensual.jpg --duration 6 --resolution 1080p
python test/test-pixverse-video.py --model v7 --prompt samples/prompt-gown.txt --ref samples/char-gown.jpg --duration 6 --resolution 1080p

python test/test-fal-video.py --model kling/v4.5-preview/image-to-video --prompt samples/prompt-madmax.txt --image samples/char-madmax.jpg --duration 6 --resolution 1080p 
python test/test-fal-video.py --model kling/v4.5-preview/image-to-video --prompt samples/prompt-toon.txt --image samples/char-toon.jpg --duration 6 --resolution 1080p
python test/test-fal-video.py --model kling/v4.5-preview/image-to-video --prompt samples/prompt-sensual.txt --image samples/char-sensual.jpg --duration 6 --resolution 1080p
python test/test-fal-video.py --model kling/v4.5-preview/image-to-video --prompt samples/prompt-gown.txt --image samples/char-gown.jpg --duration 6 --resolution 1080p
