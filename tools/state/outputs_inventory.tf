output "ansible_inventory" {
  value = <<-EOT
[app]
%{ for index, server in docker_container.server ~}
server-${index + 1} ansible_host=host.docker.internal ansible_port=${var.ssh_base_port + index}
%{ endfor ~}
[app:vars]
ansible_user=deploy
ansible_python_interpreter=/usr/bin/python3
ansible_ssh_common_args='-o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/dev/null'
EOT
}
