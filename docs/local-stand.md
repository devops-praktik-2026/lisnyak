# Локальный стенд OpenTofu и Ansible

Понадобятся Docker Compose, OpenTofu 1.10 или новее и контроллер Ansible.
MinIO собирается из проверенных Linux AMD64-бинарников и слушает только
локальные порты 9900 (S3) и 9901 (консоль). Данные хранилища лежат в отдельном
Docker-томе.

## Подготовка

Создайте отдельный SSH-ключ для учебного стенда. Укажите абсолютный путь к
открытому ключу в `TF_VAR_ssh_public_key_path`. Задайте локальные
`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` и `TF_VAR_db_password` в
окружении. Имена настроек есть в `.env.example`. Значения для MinIO и
PostgreSQL должны различаться.

```sh
docker compose -f tools/state/compose.yaml up --build -d minio
docker compose -f tools/state/compose.yaml run --rm init
cd infra/terraform
tofu init
tofu apply
tofu output -raw ansible_inventory > ../ansible/inventory.ini
```

Если каталог уже содержит локальное состояние из ПЗ 5, сначала сохраните его
резервную копию вне Git и выполните `tofu init -migrate-state`. Перед
`apply` сверьте список объектов через `tofu state list` и проверьте, что
`tofu plan` не предлагает создать весь стенд повторно. Для отдельного стенда
используйте отдельный ключ состояния.

## Настройка серверов

Соберите локальный wheel из корня репозитория и подтвердите SSH-ключи
созданных контейнеров перед подключением. Например, сверить публичный
отпечаток можно командой
`docker exec praktikum-server-1 ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`.

```sh
python3 -m pip wheel --no-deps --wheel-dir dist ./services/orders
ansible-playbook -i infra/ansible/inventory.ini --private-key <путь-к-ключу> infra/ansible/site.yml
```

Настройка `accounts_url` должна указывать на сервис клиентов из сети учебных
серверов. Вывод `ansible_inventory` по умолчанию подходит для контроллера
Ansible на хосте Docker. Для другого контроллера задайте `TF_VAR_ansible_host`.
`tofu destroy` удаляет ресурсы стенда, оставляя контейнер и том MinIO.
