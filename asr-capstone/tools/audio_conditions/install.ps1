# Builds one tool family's own Python environment for the audio-condition labels
# (findings/audio-conditions/README.md). Nothing goes into the project's .venv; Python 3.12 and uv
# live under D:\audio-labels-env, which is not in git.
#
# Usage (once per family: tagging, diarize, brouhaha; never two at once, they share one cache):
#   D:\audio-labels-env\uv\uv.exe venv --python 3.12 D:\audio-labels-env\venvs\<family>
#   powershell -File tools\audio_conditions\install.ps1 -Family <family>
#
# Changed after the 9 Dec 2026 pilot, where the first version's PyTorch download timed out and the
# next step then pulled the processor-only torch 2.15.0+cpu from PyPI while looking successful:
#   - a 15-minute network timeout, and a stop if the PyTorch step fails;
#   - tagging uses torch 2.8.0+cu128 (what the pilot ran on), not 2.11;
#   - plain torchmetrics, since torchmetrics[audio] pulls in pesq, which needs a C compiler;
#   - brouhaha itself is installed --no-deps from its repo checkout (commit 9132cbe), see
#     pilot/versions/brouhaha.txt.
# The pilot's exact versions are in findings/audio-conditions/pilot/versions/.
param([Parameter(Mandatory)][string]$Family)
$root = 'D:\audio-labels-env'
$env:UV_PYTHON_INSTALL_DIR = "$root\python"
$env:UV_CACHE_DIR = "$root\cache"
$env:UV_HTTP_TIMEOUT = '900'
$env:UV_LOCK_TIMEOUT = '5400'
$uv = "$root\uv\uv.exe"
$py = "$root\venvs\$Family\Scripts\python.exe"
$cu128 = 'https://download.pytorch.org/whl/cu128'
$torch = @{ tagging = '2.8.0'; diarize = '2.11.0'; brouhaha = '2.8.0' }[$Family]
if (-not $torch) { throw "unknown family $Family" }

& $uv pip install --python $py --index-url $cu128 --extra-index-url https://pypi.org/simple `
  --index-strategy unsafe-best-match "torch==$torch+cu128" "torchaudio==$torch+cu128"
if ($LASTEXITCODE -ne 0) { throw "PyTorch install failed; stopping so no processor-only torch slips in" }

switch ($Family) {
  'tagging' {
    & $uv pip install --python $py panns_inference torchlibrosa librosa soundfile pyloudnorm `
      torchmetrics onnxruntime requests penn 'speechbrain==1.1.2' numpy pandas scipy
  }
  'diarize' {
    & $uv pip install --python $py 'pyannote.audio==4.2.0' soundfile pandas
  }
  'brouhaha' {
    & $uv pip install --python $py 'pyannote.audio==3.3.0' 'speechbrain<1.0' 'numpy<2.0' soundfile pandas
  }
}
if ($LASTEXITCODE -ne 0) { throw "package install failed" }
& $uv pip freeze --python $py | Out-File -Encoding utf8 "$root\logs\$Family.freeze.txt"
& $py -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"
