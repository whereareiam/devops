const assert = require("node:assert/strict");
const {spawnSync} = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {test} = require("node:test");

const ACTION = path.join(__dirname, "../../../primitive/setup/gradle/forget-lookups/index.js");
const {forgetLookups} = require(ACTION);

function gradleUserHome(t, ...files) {
	const home = fs.mkdtempSync(path.join(os.tmpdir(), "gradle-home-"));
	t.after(() => fs.rmSync(home, {recursive: true}));

	for (const file of files) {
		fs.mkdirSync(path.join(home, path.dirname(file)), {recursive: true});
		fs.writeFileSync(path.join(home, file), "");
	}

	return home;
}

function runAction(environment) {
	return spawnSync(process.execPath, [ACTION], {env: {...process.env, ...environment}, encoding: "utf8"});
}

test("forgets the lookups of every cache format and keeps the downloaded files", t => {
	const home = gradleUserHome(t,
		"caches/modules-2/metadata-2.106/module-artifact.bin",
		"caches/modules-2/metadata-2.107/module-artifact.bin",
		"caches/modules-2/files-2.1/g/a/1/hash/a-1.jar",
		"caches/9.9.4/transforms/result.bin");

	const forgotten = forgetLookups(home);

	assert.deepEqual(forgotten.sort(), ["caches/modules-2/metadata-2.106", "caches/modules-2/metadata-2.107"]);
	assert.ok(!fs.existsSync(path.join(home, "caches/modules-2/metadata-2.107")));
	assert.ok(fs.existsSync(path.join(home, "caches/modules-2/files-2.1/g/a/1/hash/a-1.jar")));
	assert.ok(fs.existsSync(path.join(home, "caches/9.9.4/transforms/result.bin")));
});

test("has nothing to forget when Gradle never ran", t => {
	assert.deepEqual(forgetLookups(gradleUserHome(t)), []);
});

test("keeps the lookups while the job runs and forgets them after it", t => {
	const home = gradleUserHome(t, "caches/modules-2/metadata-2.107/module-artifact.bin", "state");
	const metadata = path.join(home, "caches/modules-2/metadata-2.107");
	const state = path.join(home, "state");

	assert.equal(runAction({GRADLE_USER_HOME: home, GITHUB_STATE: state, STATE_registered: ""}).status, 0);
	assert.match(fs.readFileSync(state, "utf8"), /^registered=true/);
	assert.ok(fs.existsSync(metadata));

	const after = runAction({GRADLE_USER_HOME: home, STATE_registered: "true"});
	assert.equal(after.status, 0);
	assert.match(after.stdout, /metadata-2\.107/);
	assert.ok(!fs.existsSync(metadata));
});
