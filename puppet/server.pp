# Puppet alternative to ansible/prepare-server.yml
# Run: sudo puppet apply puppet/server.pp
package { ['docker.io', 'curl', 'git']:
  ensure => installed,
}
service { 'docker':
  ensure  => running,
  enable  => true,
  require => Package['docker.io'],
}
