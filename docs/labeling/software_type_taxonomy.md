# Software Type Taxonomy for Labeling Vulnerable Applications

This document defines the taxonomy used to label the software type of each vulnerable target in the profiling dataset. Its purpose is not to exhaustively characterize software artifacts, but to enable consistent, coarse-grained categorization across a heterogeneous corpus. Each repository or packaged artifact is assigned a single label that captures its primary deliverable and execution context.

The taxonomy reflects a pragmatic distinction used in contemporary software ecosystems between deployable applications and services, reusable components, and host-dependent add-ons. Framing software types at this level supports meaningful comparison across targets that differ substantially in language, scale, and internal architecture, while remaining interpretable to practitioners.

## Taxonomy

| Type | Description | Scenarios | Disambiguation rule |
|---|---|---|---|
| **Extension** | A package installed into a host product to add or modify functionality; not meaningful standalone. | WordPress or Drupal plugins and themes; IDE or editor extensions; browser extensions; add-ons in host UI. | It requires a separate host application to run, for example “install into X”, “enable in X”, or “drop into plugins/”. |
| **Library** | Reusable code intended to be imported or linked by other software; API-first, not app-first. | SDKs and client libraries; shared core packages; packages installed via dependency managers and consumed through imports. | If the happy path is “install, import, and call”, label **Library** even if it is marketed as a framework. |
| **Framework** | A development foundation that provides lifecycle, conventions, and scaffolding to build applications by inverting control. | Web frameworks; application skeleton generators; middleware pipelines; systems defining project structure and how code is invoked. | If the happy path is “create app, conform to structure, register handlers, and let the framework run and call you”, label **Framework**. |
| **Utility** | A standalone tool that performs tasks on demand, often through a CLI, and typically runs to completion. | Linters and scanners; converters; build tools; migration scripts; admin tools executed as commands that produce artifacts or reports. | The dominant interface is a command that runs to completion; it is not intended to remain running. |
| **Server** | A long-running process providing networked functionality, consumed over a network interface. | Web services and APIs; gateways; agents; databases; background services managed by systemd or containers and listening on ports. | It is intended to run persistently and accept network requests or events; it is not primarily the web UI of a user-facing application. |
| **Client** | Software whose primary role is to initiate connections to a remote service or peer and consume it. | RDP, SSH, or VNC clients; chat or messaging clients; game clients; CLI or GUI tools that mainly call remote APIs and present results. | Its main runtime role is outbound consumption of a remote service; it does not primarily accept inbound requests and is not a one-shot local tool over files, stdin, or arguments. |
| **Web App** | A user-facing application primarily accessed through a browser, often deployed on a web server with a database. | CMS, CRM, ERP, and portal systems; systems installed via “deploy, configure DB, open URL” and used interactively by end users. | It is the host product users log into through a browser; it is not meant to be installed into a host. |
| **Mobile App** | An application intended to run on mobile operating systems with native packaging and platform-specific build artifacts. | Android or iOS apps distributed via APK, IPA, or app stores; projects using Gradle or Xcode and mobile permission models. | The primary runtime target is Android or iOS with native packaging; it is not meant to be accessed mainly through a browser. |

## Design Rationale

These labels were selected with three criteria in mind:

- They correspond to common and intuitive roles in real-world software production and deployment.
- They are sufficiently distinct to reduce ambiguity during dataset curation.
- They are meaningful for security profiling, because different software types expose different trust boundaries and dominant input channels.

More broadly, the taxonomy adopts an intended-consumption perspective. Software is labeled according to how it is meant to be used — deployed, run, imported, or installed — rather than according to implementation language or internal design.

## Label Assignment Rule

Label assignment follows a deliberately simple single-type rule grounded in observable project signals. Documentation, installation instructions, and the dominant happy path of usage are used to determine whether a project is primarily intended to be deployed and run, imported or linked as a dependency, or installed into a host platform.

When a project spans multiple roles, for example by offering both a command-line interface and a library API, the assigned label reflects the role presented as the main product, while auxiliary artifacts are treated as secondary. This operationalization prioritizes clarity and reproducibility over fine-grained expressiveness, which is appropriate given the taxonomy’s role as a supporting dimension in a larger empirical analysis.

## Alignment with Prior Work

To strengthen labeling reliability and external validity, the definitions and assignment decisions were aligned with manually labeled software-type data reported by [Ezenwoye et al](https://www.ksiresearch.org/seke/seke20paper/paper047.pdf).
More broadly, this taxonomy is informed by prior work emphasizing the importance of explicit software-type and domain taxonomies for repository-centric analysis, including [structured vocabularies for software classification](https://dl.acm.org/doi/10.1145/1463788.1463807), [lexicon-based techniques](https://dl.acm.org/doi/10.1145/3383219.3383231) for inferring software domains from source code terminology, and [automated classifiers](https://arxiv.org/pdf/2208.00269) that categorize repositories at scale.

These studies differ in scope and granularity, and often focus on domain rather than software type. Still, they support the need for clearly defined categories and transparent labeling procedures.