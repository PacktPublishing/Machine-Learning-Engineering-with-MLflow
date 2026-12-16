FROM python:3.10.11-slim-bullseye

# Pinned development tools (see requirements.in). git is no longer installed: none of
# the pinned requirements is a git dependency.
COPY docker/python-dev/requirements.txt /install/
RUN pip install --no-cache-dir -r /install/requirements.txt && \
    rm -rf /install

COPY ./ /repo/
WORKDIR /repo/
CMD ["tox"]
