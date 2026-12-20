# Thijs · First customer workshop

Start here. Aim to demonstrate a working prediction, a failure you can explain and a recovery. Use a personal lab or approved development machine. No customer data. This lab runs locally and does not require access to HPE PCAI.

## Friday · Prepare the laptop

Extract the entire folder. Install Python 3.11 or 3.12, then open a terminal in the folder containing this file. Use one of the following options.

**Windows, Command Prompt**

    py -3.12 -m venv .venv
    .venv\Scripts\activate.bat

**macOS or Linux, Bash**

    python3 -m venv .venv
    source .venv/bin/activate

Activate the same environment in each extra terminal. The virtual environment separates Python packages. A notebook kernel is the running Python process. Check that the executable printed in the first cell belongs to .venv.

    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    python -m pip check
    python -m jupyterlab

Open Lab.ipynb. Complete sections 1–3. Change the corner color. Find the two tickets that should be escalated. Which customer is missing from an inner join? Expected answers are tickets 1 and 5, and Delta. Everything resets when you rerun the data cells.

## Saturday · Use a terminal

Use Bash in Linux or WSL for this part. Stay in the same operating system throughout each exercise. Do not mix Windows and WSL virtual environments.

    mkdir -p practice/logs
    cd practice
    pwd
    ls -la
    printf 'INFO start\nERROR missing input\n' > logs/demo.log
    chmod 640 logs/demo.log
    ls -l logs/demo.log
    grep ERROR logs/demo.log
    tail -n 2 logs/demo.log
    sleep 240 &
    jobpid=$!
    ps -p "$jobpid" -o pid,cmd
    kill -TERM "$jobpid"
    cd ..

640 means owner read/write, group read, others no access. Try tail -f practice/logs/demo.log and stop following with Ctrl+C. On systemd machines, journalctl -u docker -n 20 reads recent Docker service logs if available. Docker Desktop may manage the daemon elsewhere.

## Docker · One website in a container

Use a local Docker Engine or Docker Desktop with Linux containers. Download images before the workshop. Run commands in the extracted folder in Bash.

    docker version
    docker run -d --name pcai-square -p 127.0.0.1:8080:80 -v "$PWD/square.html:/usr/share/nginx/html/index.html:ro" nginx:alpine
    docker ps
    curl -I http://127.0.0.1:8080
    docker logs pcai-square
    docker exec pcai-square ls -l /usr/share/nginx/html
    docker stop pcai-square
    docker ps -a
    docker start pcai-square

Open http://127.0.0.1:8080 and refresh. Check the access log. Which port is inside the container? Which file is mounted read-only? The browser renders the square. Nginx serves the file. Remove only this disposable exercise container when done.

    docker rm -f pcai-square

## Kubernetes · Deploy, break and recover

Install [kind](https://kind.sigs.k8s.io/docs/user/quick-start/), [kubectl](https://kubernetes.io/docs/tasks/tools/) and optionally [Helm](https://helm.sh/docs/intro/install/). Keep Docker running. Use a new local cluster. All commands specify its context.

    kind create cluster --name pcai-lab
    kubectl --context kind-pcai-lab get nodes
    kubectl --context kind-pcai-lab create deployment demo --image=nginx:alpine
    kubectl --context kind-pcai-lab rollout status deployment/demo --timeout=120s
    kubectl --context kind-pcai-lab expose deployment demo --port=80
    kubectl --context kind-pcai-lab port-forward service/demo 8081:80

Open http://127.0.0.1:8081 for the standard Nginx welcome page. Stop forwarding with Ctrl+C. A deployment manages replicas. A service gives the pods a stable address. Delete one managed pod and watch the controller replace it.

    kubectl --context kind-pcai-lab logs deployment/demo
    kubectl --context kind-pcai-lab delete pod -l app=demo
    kubectl --context kind-pcai-lab get pods
    kubectl --context kind-pcai-lab set image deployment/demo nginx=nginx:pcai-missing-tag
    kubectl --context kind-pcai-lab get pods
    kubectl --context kind-pcai-lab describe pods -l app=demo
    kubectl --context kind-pcai-lab get events --sort-by=.metadata.creationTimestamp

Look for ErrImagePull or ImagePullBackOff. The old replica may still be healthy. Look at the requested tag before blaming the GPU. Restore the last revision.

    kubectl --context kind-pcai-lab rollout undo deployment/demo
    kubectl --context kind-pcai-lab rollout status deployment/demo
    kubectl --context kind-pcai-lab create deployment waiting --image=nginx:alpine
    kubectl --context kind-pcai-lab set resources deployment/waiting --requests=cpu=999
    kubectl --context kind-pcai-lab describe pods -l app=waiting
    kubectl --context kind-pcai-lab set resources deployment/waiting --requests=cpu=100m

Find FailedScheduling and insufficient CPU on a typical laptop. This simulates a resource shortage. A GPU request would require a compatible node and device plugin. For Helm, inspect the chart before installing it.

    helm create hello
    helm template example ./hello
    helm install example ./hello --kube-context kind-pcai-lab
    helm list --kube-context kind-pcai-lab
    helm uninstall example --kube-context kind-pcai-lab

When finished, remove only the disposable cluster you just created. This removes all its workloads.

    kind delete cluster --name pcai-lab

## Sunday · Model lifecycle and retrieval

1. Complete section 4 of Lab.ipynb together. Keep the notebook, tracking UI and prediction server in separate terminals. On Windows, if the model server needs a Unix runtime, run the whole Python lab in WSL using a new venv there.
2. Run python rag.py in a terminal. Press Enter at each prompt for the first retrieval. Repeat with semantic embeddings if downloads are allowed. The first run downloads a model. Compare "When should an unresolved case go to a specialist?" with "escalate open tickets". Ask "What is the holiday allowance?" A nearest neighbour can be irrelevant.
3. For generation, open Unsloth Studio or Desktop separately, load a small chat model and check it in chat first. Create a temporary key under Settings → API keys if available. Use the actual local port shown in the app. In rag.py answer y to the last prompt. Enter the port, key and exact loaded model ID. Revoke the key afterwards. No public endpoint or LAN access is required. If running in separate operating systems, run rag.py on the same host as Unsloth. A 401 suggests authentication, a 404 suggests a route or model mismatch. Connection refused suggests the host or port. [Unsloth API](https://unsloth.ai/docs/basics/api)
4. Record what you actually ran. Keep the MLflow run ID, a prediction and one failure with its fix. Mark S3 as simulated. Distinguish local exercises from customer implementations.

**Interview drill** · A customer has a model in the registry, but the application cannot get predictions. What do you check? Explain the difference between a saved model, a running process, a reachable endpoint and a valid request.
