ARG BASE=alpine:3.22
FROM ${BASE}
COPY requirements.txt /tmp/portal.txt
RUN apk add --no-cache python3 py3-pip py3-numpy py3-pandas py3-scikit-learn py3-cryptography py3-bcrypt py3-pydantic py3-sqlalchemy \
 && python3 -m venv --system-site-packages /venv \
 && /venv/bin/pip install --no-cache-dir -r /tmp/portal.txt python-jose==3.5.0 passlib==1.7.4 pydantic-settings==2.7.1 python-multipart==0.0.22 apscheduler==3.11.0 openpyxl==3.1.5 alembic==1.16.5 tzdata segno==1.6.6 \
 && adduser -D -u 10001 plant && mkdir /state && chown plant /state
RUN /venv/bin/pip install --no-cache-dir bcrypt==4.0.1
ENV PATH=/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER plant
WORKDIR /state
