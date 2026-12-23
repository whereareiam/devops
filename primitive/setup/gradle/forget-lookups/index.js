const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

/**
 * Deletes what Gradle remembers about its library lookups, and keeps the libraries it downloaded.
 *
 * Gradle never asks again for a file a repository once reported missing. The answers lie in one index per cache
 * format, together with the lookups that succeeded, so the index goes as a whole. Gradle then looks each library up
 * again and takes a file it still has from its cache instead of downloading it.
 */
function forgetLookups(gradleUserHome) {
	const caches = path.join(gradleUserHome, "caches");

	return directories(caches, "modules-")
		.flatMap(modules => directories(modules, "metadata-"))
		.map(metadata => {
			fs.rmSync(metadata, {recursive: true});
			return path.relative(gradleUserHome, metadata);
		});
}

function directories(parent, prefix) {
	if (!fs.existsSync(parent)) return [];

	return fs.readdirSync(parent, {withFileTypes: true})
		.filter(entry => entry.isDirectory() && entry.name.startsWith(prefix))
		.map(entry => path.join(parent, entry.name));
}

// GitHub runs this file twice: as the step, which only marks that it ran, and after the job, which finds the mark.
function run() {
	if (!process.env.STATE_registered) {
		fs.appendFileSync(process.env.GITHUB_STATE, `registered=true${os.EOL}`);
		return;
	}

	const gradleUserHome = process.env.GRADLE_USER_HOME || path.join(os.homedir(), ".gradle");
	const forgotten = forgetLookups(gradleUserHome);
	console.log(`The job failed, so its Gradle cache forgets its library lookups: ${forgotten.join(", ") || "none"}`);
}

if (require.main === module) run();

module.exports = {forgetLookups};
