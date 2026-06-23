import './style.css';

// 1. 화면 탭 전환 로직
const screenHome = document.getElementById('screen-home') as HTMLElement;
const screenStatics = document.getElementById('screen-statics') as HTMLElement;
const screenSetting = document.getElementById('screen-setting') as HTMLElement;

const tabHome = document.getElementById('tab-home') as HTMLButtonElement;
const tabStatics = document.getElementById('tab-statics') as HTMLButtonElement;
const tabSetting = document.getElementById('tab-setting') as HTMLButtonElement;

function hideAllScreens() {
  screenHome.classList.remove('active');
  screenStatics.classList.remove('active');
  screenSetting.classList.remove('active');
}

tabHome.addEventListener('click', () => { hideAllScreens(); screenHome.classList.add('active'); });
tabStatics.addEventListener('click', () => { hideAllScreens(); screenStatics.classList.add('active'); });
tabSetting.addEventListener('click', () => { hideAllScreens(); screenSetting.classList.add('active'); });

tabHome.click();

// 2. 실시간 마이크 녹음 로직
const startBtn = document.getElementById('startBtn') as HTMLButtonElement;
const stopBtn = document.getElementById('stopBtn') as HTMLButtonElement;
const audioPlayback = document.getElementById('audioPlayback') as HTMLAudioElement;

let mediaRecorder: MediaRecorder | null = null;
let audioChunks: Blob[] = [];

startBtn.addEventListener('click', async () => {
  try {
    // 마이크 권한 요청
    const stream = await navigator.mediaDevices.getUserMedia({ audio : true });
    mediaRecorder = new MediaRecorder(stream);
  
    // 소리가 들어올 때마다 배열에 담기
    mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) {
        audioChunks.push(event.data);
      }
    };

    // 정지 버튼 누르면 바구니 조각에 오디오 파일 뭉치기
    mediaRecorder.onstop = () => {
      const audioBlob = new Blob(audioChunks, { type : 'audio/webm' });
      audioPlayback.src = URL.createObjectURL(audioBlob);

      // 플레이어 연결하고 화면에 보여주기
      audioPlayback.style.display = 'block';
      audioChunks = [];
    };
  
    mediaRecorder.start();
    console.log("녹음 시작");

    startBtn.disabled = true;
    stopBtn.disabled = false;
  
  } catch (err) {
    console.error("마이크 에러:", err);
  }
});

stopBtn.addEventListener('click', () => {
  if (mediaRecorder && mediaRecorder.state === "recording") {
    mediaRecorder.stop();
    mediaRecorder.stream.getTracks().forEach(track => track.stop());
    console.log("녹음 종료!")

    startBtn.disabled = false;
    stopBtn.disabled = true;

  }
});