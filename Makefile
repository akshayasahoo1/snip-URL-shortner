.PHONY: prepare prepare-puppet up check down logs
prepare:
	ansible-playbook -i ansible/inventory.ini ansible/prepare-server.yml --ask-become-pass
prepare-puppet:
	sudo puppet apply puppet/server.pp
up:
	cd terraform && terraform init && terraform apply -auto-approve
check:
	ansible-playbook -i ansible/inventory.ini ansible/check.yml
logs:
	docker logs -f snip-app
down:
	cd terraform && terraform destroy -auto-approve
