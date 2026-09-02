# API Gateway & Rate Limiter

A centralized **API Gateway and distributed Rate Limiter** built with FastAPI, Redis, Docker, and GitHub Actions to explore backend security, traffic management, and scalable system design.

## Overview

This project provides a single entry point for client requests and forwards them to internal services while protecting those services from direct internet exposure.

The gateway also controls incoming traffic using the **Token Bucket algorithm**, allowing legitimate traffic bursts while preventing excessive requests.

```text
Client
   |
   v
API Gateway
  FastAPI
   |
   +----------+
   |          |
   v          v
 Redis    Internal Services
   |
Rate Limit
   State
```

## Key Features

* Centralized API Gateway using **FastAPI**
* Reverse proxy for internal services
* **Token Bucket** rate-limiting algorithm
* Distributed rate-limit state using **Redis**
* Protection against high-volume and brute-force traffic
* HTTP `429 Too Many Requests` responses
* Dockerized Redis environment
* Automated testing with **Pytest**
* Continuous Integration using **GitHub Actions**

## Why These Technologies?

| Technology         | Why?                                                                                     |
| ------------------ | ---------------------------------------------------------------------------------------- |
| **FastAPI**        | High performance and asynchronous support for handling API requests efficiently          |
| **Token Bucket**   | Allows controlled bursts of legitimate traffic while maintaining a fixed request rate    |
| **Redis**          | Provides fast, centralized storage for sharing rate-limit state across gateway instances |
| **Docker**         | Keeps Redis isolated and provides a consistent environment for development and testing   |
| **Pytest**         | Simple and reliable framework for testing Python applications                            |
| **GitHub Actions** | Automatically runs tests whenever changes are pushed to the repository                   |

## How Rate Limiting Works

The Token Bucket algorithm maintains a bucket of tokens that are refilled at a fixed rate.

Each incoming request consumes one token.

```text
                Request
                   |
                   v
            Check Token Bucket
                   |
             +-----+-----+
             |           |
       Token Available   No Token
             |           |
             v           v
          Allow       Reject
          Request     HTTP 429
```

This approach allows short bursts of legitimate traffic while preventing sustained excessive requests.

## Distributed Rate Limiting

Redis acts as the centralized state store for the rate limiter.

Instead of each gateway instance maintaining its own counter:

```text
Gateway 1 ──┐
            |
Gateway 2 ──┼──> Redis
            |
Gateway 3 ──┘
```

All gateway instances can access the same rate-limit state, keeping traffic limits consistent across the system.

## Testing

The system uses **Pytest** with isolated Redis service containers to simulate rapid-fire traffic.

Tests verify that:

* Requests within the configured limit are accepted
* Excessive requests are rejected
* HTTP `429` responses are returned correctly
* Rate-limit state is maintained through Redis
* The gateway behaves correctly under high-volume traffic

## CI Pipeline

Every code change triggers the GitHub Actions pipeline.

```text
Code Push
    |
    v
GitHub Actions
    |
    v
Start Redis
    |
    v
Run Pytest
    |
    v
Pass / Fail
```

This ensures that rate-limiting and gateway functionality are automatically validated before deployment.

## Tech Stack

**Backend:** FastAPI, Python
**Rate Limiting:** Token Bucket
**State Management:** Redis
**Containerization:** Docker
**Testing:** Pytest
**CI/CD:** GitHub Actions

## Project Goal

The goal of this project was to gain practical experience in building **secure, scalable, and distributed backend infrastructure** and understand how API gateways, rate limiting, centralized state management, containerization, testing, and CI/CD work together.
