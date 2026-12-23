using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class CrashBateau : MonoBehaviour
{
    [SerializeField] private GameObject bateauAuLoin;
    [SerializeField] private GameObject crash;
    [SerializeField] private GameObject eclair;
    [Header("Tonnerre")]
    [SerializeField] private AudioSource sourceTonnerre;
    [SerializeField] private AudioClip sonsTonnerre;
    [Header("Crash")]
    [SerializeField] private AudioSource sourceCrash;
    [SerializeField] private AudioClip sonsCrash;
    [Header("Horn")]
    [SerializeField] private AudioSource sourceHorn;
    [SerializeField] private AudioClip sonsHorn;
    [Header("Crash")]
    [SerializeField] private Transform departCrash;
    [SerializeField] private Transform epave;
    [SerializeField] private float vitesseBateau =8.0f;


    [SerializeField] private bool dejaFait=false;
    bool corneJouee = false;


    [ContextMenu("Declencher")]
    public void Declencher()
    {
        if (dejaFait)
        {
            return;
        }
        dejaFait = true;

        StartCoroutine(Crash());
    }

    public IEnumerator Crash()
    {   
        bateauAuLoin.transform.position=departCrash.position;
        bateauAuLoin.transform.rotation=departCrash.rotation;
  
        while (Vector3.Distance(bateauAuLoin.transform.position, epave.position) > 5f)
        {

            bateauAuLoin.transform.position=Vector3.MoveTowards(bateauAuLoin.transform.position,epave.position,vitesseBateau * Time.deltaTime);
            yield return null;
            if (Vector3.Distance(bateauAuLoin.transform.position, epave.position) <= 55f && !corneJouee)
            {
                sourceHorn.transform.position = bateauAuLoin.transform.position;
                sourceHorn.PlayOneShot(sonsHorn);
                corneJouee=true;
            }
        }

        
        eclair.SetActive(true);
        bateauAuLoin.SetActive(false);
        crash.SetActive(true);
        yield return new WaitForSeconds(0.15f);

        eclair.SetActive(false);
        yield return new WaitForSeconds(0.1f);

        eclair.SetActive(true);
        yield return new WaitForSeconds(0.2f);

        eclair.SetActive(false);
        yield return new WaitForSeconds(0.4f);
        sourceTonnerre.transform.position = eclair.transform.position;
        sourceTonnerre.PlayOneShot(sonsTonnerre);
        yield return new WaitForSeconds(0.5f);
        sourceCrash.PlayOneShot(sonsCrash);
        
    }

}
