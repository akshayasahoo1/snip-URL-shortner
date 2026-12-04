terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

# Private network: nginx -> app
resource "docker_network" "net" {
  name = "snip-net"
}

# Volume keeps the database even if the container is recreated
resource "docker_volume" "data" {
  name = "snip-data"
}

resource "docker_image" "app" {
  name = "snip-app:latest"
  build {
    context = "${path.module}/../app"
  }
  triggers = {
    dir_sha = sha1(join("", [for f in fileset("${path.module}/../app", "**") : filesha1("${path.module}/../app/${f}")]))
  }
}

resource "docker_container" "app" {
  name    = "snip-app"
  image   = docker_image.app.image_id
  env     = ["APP_ENV=${var.environment}"]
  restart = "unless-stopped"

  volumes {
    volume_name    = docker_volume.data.name
    container_path = "/data"
  }
  networks_advanced {
    name = docker_network.net.name
  }
}

resource "docker_image" "nginx" {
  name = "nginx:alpine"
}

resource "docker_container" "nginx" {
  name    = "snip-nginx"
  image   = docker_image.nginx.image_id
  restart = "unless-stopped"

  ports {
    internal = 80
    external = var.public_port
  }
  volumes {
    host_path      = abspath("${path.module}/../nginx/default.conf")
    container_path = "/etc/nginx/conf.d/default.conf"
    read_only      = true
  }
  networks_advanced {
    name = docker_network.net.name
  }
  depends_on = [docker_container.app]
}
